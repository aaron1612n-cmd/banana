"""Polite Wikimedia Commons API client with retry/backoff."""
import json, time, urllib.parse, urllib.request, urllib.error, sys

UA = "BananaPhotoCatalog/1.0 (personal openly-licensed photo collection) python-urllib"
API = "https://commons.wikimedia.org/w/api.php"


def get(url, tries=10, binary=False, timeout=60):
    import subprocess
    delay = 3
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "-f", "--max-time", str(timeout), "-A", UA, url], capture_output=True)
        if r.returncode == 0:
            return r.stdout if binary else r.stdout.decode()
        time.sleep(delay); delay = min(delay * 2, 90)
    raise RuntimeError(f"failed after {tries}: {url}")


def _old_get(url, tries=8, binary=False, timeout=60):
    delay = 2
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                return data if binary else data.decode()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                ra = e.headers.get("retry-after")
                wait = min(int(ra), 60) if ra and ra.isdigit() else delay
                time.sleep(wait)
                delay = min(delay * 2, 60)
                continue
            raise
        except Exception:
            time.sleep(delay)
            delay = min(delay * 2, 60)
    raise RuntimeError(f"failed after {tries}: {url}")


def api(**params):
    params.setdefault("format", "json")
    params.setdefault("formatversion", "2")
    params.setdefault("maxlag", "5")
    url = API + "?" + urllib.parse.urlencode(params)
    for _ in range(6):
        txt = get(url)
        try:
            d = json.loads(txt)
        except json.JSONDecodeError:
            time.sleep(5)
            continue
        if "error" in d and d["error"].get("code") == "maxlag":
            time.sleep(5)
            continue
        return d
    raise RuntimeError("bad api responses")


def api_all(**params):
    cont = {}
    while True:
        d = api(**params, **cont)
        yield d
        if "continue" not in d:
            break
        cont = d["continue"]
