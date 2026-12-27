"""Make candidate pictures ahead of time, so they can be looked at before they post.

    python pipeline/prepare_pictures.py

Reads content/picture-requests.json, a list like [{"day": 3, "seed": 7}], optionally with
"model" and "prompt", and saves each raw picture in candidates/. It publishes nothing.
"""
import json, sys, time

import config as c
import generate as g

out = c.ROOT / "candidates"
out.mkdir(exist_ok=True)
for r in json.loads((c.ROOT / "content" / "picture-requests.json").read_text(encoding="utf-8")):
    path = out / f"day-{r['day']:03d}-{r.get('model', 'default')}-{r['seed']}.jpg"
    if path.exists():
        continue
    try:
        picture = g.fetch_character(g.load_post(r["day"])["scene"], tries=2, seed=r["seed"],
                                    model=r.get("model"), prompt=r.get("prompt"))
    except SystemExit as e:             # one missing candidate should not stop the others
        print(f"{path.name}: {e}", file=sys.stderr)
        continue
    picture.save(path, "JPEG", quality=92)
    print(path, picture.size)
    time.sleep(45)          # the free service allows about one picture per 45 seconds
