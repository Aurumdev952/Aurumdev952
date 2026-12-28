"""Yellow gold: the GitHub profile."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from .. import cards as c
from ..data import USER, get, shares, token

# Notebook size is mostly saved output, not code.
NOT_CODE = {"Jupyter Notebook"}


def fetch():
    auth = {"Authorization": "bearer " + token("GITHUB_TOKEN", "gh", "auth", "token")}

    def gql(query):
        res, _ = get("https://api.github.com/graphql", auth, {"query": query})
        if res.get("errors"):
            raise RuntimeError(res["errors"])
        return res["data"]["user"]

    today = datetime.now(timezone.utc).date()

    # One small query per year. Asking for everything at once exceeds GitHub's resource limits.
    def year(y):
        d = gql(f'{{user(login:"{USER}"){{contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z")'
                "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}")
        weeks = d["contributionsCollection"]["contributionCalendar"]["weeks"]
        return {c["date"]: c["contributionCount"] for w in weeks for c in w["contributionDays"] if c["date"][:4] == str(y)}

    with ThreadPoolExecutor(4) as pool:
        days = {k: v for part in pool.map(year, range(2022, today.year + 1)) for k, v in part.items() if k <= str(today)}
    repos = gql(f'{{user(login:"{USER}"){{repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC)'
                "{totalCount nodes{languages(first:20){edges{size node{name}}}}}}}")["repositories"]
    sizes = Counter()
    for repo in repos["nodes"]:
        for e in repo["languages"]["edges"]:
            if e["node"]["name"] not in NOT_CODE:
                sizes[e["node"]["name"]] += e["size"]
    return {"days": days, "languages": shares(sizes), "repos": repos["totalCount"]}


def years(days):
    out = Counter()
    for day, n in days.items():
        out[day[:4]] += n
    return dict(out)


def cards(d):
    a, total = c.YELLOW, sum(list(d["days"].values())[-364:])
    yield "hero", c.hero(a, "Benjamin", ["Software engineer in Rwanda.", "Backend, systems, applied AI."], "Au, element 79. Benjamin, software engineer in Rwanda. A turning model of a gold atom.")
    yield "skyline", c.skyline(a, d["days"], "contributions in the last 52 weeks", years(d["days"]), f"{total:,} GitHub contributions in the last 52 weeks, drawn as a skyline of gold bars.")
    yield "assay", c.assay(a, d["languages"], f"What {d['repos']} public repositories are made of", "Languages by code size: " + ", ".join(f"{k} {v}%" for k, v in d["languages"]))
    yield "bench", c.bench(a, "Tools as a periodic table: languages, frameworks, data and messaging, operations, AI and craft.")
    for slug, *card in (
        ("early-signals", "Early Signals", ["Gastric cancer surveillance for", "Rwanda, on synthetic records."], "TypeScript", c._pulse),
        ("gitstars", "gitstars", ["Your GitHub stars as a 3D galaxy", "you can fly through and search."], "TypeScript", c._galaxy),
        ("growing-nca", "Growing NCA", ["One cell grows into a lizard, and", "regrows whatever you erase."], "Rust and PyTorch", c._cells),
        ("path-tracer", "Path Tracer", ["AR arrows on the floor that lead", "you through big buildings."], "Kotlin", c._trail),
        ("kamehameha", "Kamehameha", ["Your Claude Code context window", "as a pixel-art beam struggle."], "TypeScript", c._beam),
        ("audio-editor", "Audio Editor", ["Cut interviews and caption them", "in Kinyarwanda and English."], "Rust", c._wave),
    ):
        yield slug, c.project(a, *card)
