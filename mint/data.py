"""Shared fetching. Any failure raises, so the last good cards stay published."""
import json
import os
import subprocess
from urllib.request import Request, urlopen

USER = "Aurumdev952"


def get(url, headers=None, body=None):
    req = Request(url, data=body and json.dumps(body).encode(), headers={"User-Agent": "mint", **(headers or {})})
    with urlopen(req, timeout=60) as res:
        return json.load(res), res.headers


def token(env, *cmd):
    return os.environ.get(env) or subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def shares(sizes):
    total = sum(sizes.values())
    return [[k, round(100 * v / total, 1)] for k, v in sizes.most_common(6)]
