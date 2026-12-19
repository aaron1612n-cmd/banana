# Banana runbook

How to add more images to this collection.

## Rules
- Only public-domain or openly licensed images, each credited in `CREDITS.csv`.
- Existing file names never change. New files go into `images/<topic>/<title-slug>.jpg`, at most 900 per folder (GitHub cuts folder listings at 1,000).
- Nothing that isn't a banana and nothing not safe for work. Every new batch goes through the CLIP filters before it's added:
  - title names a banana in any language: drop if the score is under 0.25
  - no banana word in the title: drop if the score is under 0.6
- Skip ambiguous search words: "banana slug", "platano" without the accent (Italian for plane tree), "muz". For other-language searches, keep a result only if its title names a banana.
- Skip images already in the repo (match on iNaturalist photo id or source page).
- Work directly on `main`.

## Steps
1. Unpack the state into a scratch folder S: `tar -xzf tools/state/state.tar.gz -C $S`, then `cp tools/scripts/*.py $S/scripts/`. The archive holds `all.dl.json` (download status and repo path for every item), the per-source manifests and the CLIP score files.
2. Collect: `collect*.py` (Openverse, resumable), `inat.py`, `commons.py`. The scripts in `tools/real-photos/scripts/` do larger Commons and iNaturalist runs and sort by subject.
3. Download into a staging folder outside the repo, resized to 800px or less: `RESIZE=800 ONLY=other python3 -I download.py <state>.json stage <manifest>`.
4. Filter staging with `classify.py` and `nsfw.py`. They need CPU torch (`--index-url https://download.pytorch.org/whl/cpu`) and `transformers`.
5. Check new images by eye with `sheets.py` (numbered contact sheets).
6. Move kept files into `images/` with `organize.py all.dl.json <repo> <manifests>`, which also rewrites `CREDITS.csv`. Update the counts in the README.
7. Commit and push in batches of about 1 GB. GitHub refuses pushes over 2 GB.

## Limits and gotchas
- The repo is about 8 GB. GitHub recommends staying under 10 GB, so keep new images small.
- Wikimedia's image server rate-limits (HTTP 429): use curl rather than Python urllib, thumbnails rather than originals, and back off. Openverse allows about 20 requests a minute.
- Other sources worth trying: GBIF and Smithsonian Open Access.
- `pkill -f <pattern>` matches the calling shell, so kill by PID instead. Run long jobs with `nohup`. `classify.py` resumes from its score file after a restart.
