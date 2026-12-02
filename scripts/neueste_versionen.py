#!/usr/bin/env python3
"""Prüft, ob die CI wirklich das neueste stabile Python verwendet.

    python scripts/neueste_versionen.py --python 3.15.2

Vergleicht mit der Liste von actions/python-versions (daraus installiert setup-python).
Exit-Code 1, wenn eine neuere stabile Version existiert.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request

MANIFEST = "https://raw.githubusercontent.com/actions/python-versions/main/versions-manifest.json"


def als_tupel(v: str) -> tuple:
    return tuple(int(t) for t in v.split(".")[:3])


def neueste_stabile(manifest: list) -> str:
    return max((e["version"] for e in manifest if e.get("stable")), key=als_tupel)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--python", default=".".join(map(str, sys.version_info[:3])),
                    help="zu prüfende Version (Standard: dieses Python)")
    args = ap.parse_args(argv)
    with urllib.request.urlopen(MANIFEST, timeout=30) as r:  # nosec B310: feste https-URL
        manifest = json.load(r)
    neu = neueste_stabile(manifest)
    print(f"verwendet: Python {args.python}, neueste stabile: {neu}")
    if als_tupel(args.python) < als_tupel(neu):
        print(f"::error::Nicht das neueste Python: {args.python} statt {neu}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
