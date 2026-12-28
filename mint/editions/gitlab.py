"""Rose gold: the gitlab.com profile."""
from collections import Counter
from datetime import datetime, timedelta, timezone

from .. import cards as c
from ..data import USER, get


def fetch():
    api = f"https://gitlab.com/api/v4/projects/{USER}%2Frustref"
    hours, page = Counter(), "1"
    while page:
        commits, headers = get(f"{api}/repository/commits?per_page=100&page={page}")
        for commit in commits:
            at = datetime.fromisoformat(commit["authored_date"]).astimezone(timezone(timedelta(hours=2)))
            hours[at.strftime("%Y-%m-%dT%H")] += 1
        page = headers.get("X-Next-Page")
    return {"hours": dict(sorted(hours.items()))}


def cards(d):
    a = c.ROSE
    yield "hero", c.hero(a, "Benjamin", ["Native graphics tools in Rust.", "Built in Rwanda."], "Au, element 79, in rose gold. Benjamin builds native graphics tools in Rust.")
    yield "board", c.board(a, "RustRef, a canvas for reference images. A loose pile of pictures snaps into a tidy block.")
    yield "pour", c.pour(a, d["hours"], f"{sum(d['hours'].values())} commits to RustRef, hour by hour.")
    yield "rune", c.project(a, "Rune", ["The fork that draws RustRef: a", "native GPU-rendered UI framework."], "Rust and WGSL", c._glass)
    yield "github", c.project(a, "More on GitHub", ["Early Signals, gitstars, Path Tracer", "and the rest of the workshop."], "TypeScript, Python, Rust, Kotlin", c._galaxy)
