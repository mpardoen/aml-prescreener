"""Download the source texts for the part-B prototype from lagen.nu (structured JSON).

- Lag (2017:630): every consolidated version listed by the versions endpoint.
- FFFS 2017:11: current consolidated text only (lagen.nu keeps no versions for regulations).
- Regulation (EU) 2024/1624 (AMLR), Swedish text.

The English AMLR comes from Cellar and is already in $LEGAL_CORPUS/raw/ (see research/SOURCES.md).
Output: $LEGAL_RAW (default legal/data/raw/lagennu). Run: python -I fetch.py   (skips files already present)
"""
import json
import os
import time
import urllib.parse
import urllib.request

API = "https://lagen.nu/api/v1"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("LEGAL_RAW", os.path.join(HERE, "data", "raw", "lagennu"))
HEADERS = {"User-Agent": "aml-prescreener research prototype (part B)"}


def get(path, **params):
    url = f"{API}/{path}?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(name, data):
    with open(os.path.join(OUT, name), "wb") as f:
        f.write(data)


def main():
    os.makedirs(OUT, exist_ok=True)
    versions = json.loads(get("document/versions", uri="https://lagen.nu/2017:630"))
    save("2017-630-versions.json", json.dumps(versions, ensure_ascii=False, indent=1).encode("utf-8"))
    for v in versions["versions"]:
        name = "2017-630_" + v["version"].replace(":", "-") + ".json"
        if os.path.exists(os.path.join(OUT, name)):
            continue
        save(name, get("document", uri=v["uri"], format="json"))
        print("saved", name, v["ikraft"])
        time.sleep(1)
    for name, uri in [("fffs-2017-11.json", "https://lagen.nu/fffs/2017:11"),
                      ("amlr-sv.json", "https://lagen.nu/celex/32024R1624")]:
        if not os.path.exists(os.path.join(OUT, name)):
            save(name, get("document", uri=uri, format="json"))
            print("saved", name)
            time.sleep(1)


if __name__ == "__main__":
    main()
