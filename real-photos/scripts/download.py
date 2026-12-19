"""Download images listed in a jsonl (fields: key, url) into a folder, skipping existing files."""
import json, os, sys, time, threading, queue, urllib.request, urllib.error

UA = "BananaPhotoCatalog/1.0 (personal openly-licensed photo collection) python-urllib"
jobs_file, outdir, nthreads = sys.argv[1], sys.argv[2], int(sys.argv[3])
min_gap = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0  # seconds between request starts (global)
os.makedirs(outdir, exist_ok=True)
q = queue.Queue()
for l in open(jobs_file):
    j = json.loads(l)
    path = os.path.join(outdir, j["key"] + ".jpg")
    if not os.path.exists(path):
        q.put((j["url"], path))
total = q.qsize()
lock = threading.Lock()
state = {"ok": 0, "fail": 0, "last": 0.0, "pause_until": 0.0}
fails = open(os.path.join(outdir, "_failed.txt"), "a")


def pace():
    with lock:
        now = time.time()
        wait = max(state["last"] + min_gap - now, state["pause_until"] - now, 0)
        state["last"] = now + wait
    if wait:
        time.sleep(wait)


def worker():
    while True:
        try:
            url, path = q.get_nowait()
        except queue.Empty:
            return
        for attempt in range(8):
            pace()
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                data = urllib.request.urlopen(req, timeout=60).read()
                if len(data) < 500 or not (data[:3] == b"\xff\xd8\xff" or data[:4] == b"\x89PNG" or data[8:12] == b"WEBP"):
                    raise ValueError("not an image")
                tmp = path + ".part"
                open(tmp, "wb").write(data)
                os.replace(tmp, path)
                with lock:
                    state["ok"] += 1
                break
            except urllib.error.HTTPError as e:
                if e.code == 404 or e.code == 403:
                    attempt = 99
                    break
                if e.code == 429:
                    ra = e.headers.get("retry-after")
                    with lock:
                        state["pause_until"] = max(state["pause_until"], time.time() + min(int(ra) if ra and ra.isdigit() else 30, 120))
                time.sleep(2 * (attempt + 1))
            except Exception:
                time.sleep(2 * (attempt + 1))
        else:
            attempt = 99
        if attempt == 99:
            with lock:
                state["fail"] += 1
                fails.write(url + "\n"); fails.flush()


ts = [threading.Thread(target=worker, daemon=True) for _ in range(nthreads)]
for t in ts: t.start()
while any(t.is_alive() for t in ts):
    time.sleep(30)
    print(f"{state['ok']} ok, {state['fail']} failed of {total}", flush=True)
print("DONE", state)
