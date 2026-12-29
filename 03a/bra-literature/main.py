"""Experiment runner for Activity 8 (03a/bra-literature): bibliographic search of 'biased randomization' papers and a
table by application area.

Scopus and Google Scholar have no open API, so the search uses OpenAlex (https://openalex.org), an open index of
scholarly works: a broad query in titles and abstracts is downloaded once (cached in results/openalex_raw.json.gz with
the query date) and filtered locally with an exact regular expression, then every paper is assigned to an
application area by keyword rules on its title and abstract.
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np

from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

QUERY = ('("biased randomization" OR "biased randomisation" OR "biased-randomized" OR "biased-randomised") AND '
         "(heuristic OR heuristics OR metaheuristic OR metaheuristics OR algorithm OR optimization OR optimisation)")
EXACT = re.compile(r"biased[\s-]*randomi[sz](?:ation|ed|ing)", re.IGNORECASE)
RAW_JSON = EXERCISE_DIR / "results" / "openalex_raw.json.gz"
# Application areas, checked in this order (first match wins); keywords are matched on title + abstract.
AREAS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Computational geometry (BRIO, other meaning)", ("delaunay", "triangulation", "insertion order", "brio", "discrepancy")),
    ("Statistics and trials (other meaning)", ("observational study", "instrumental variable", "clinical", "trial", "premature")),
    ("Arc routing", ("arc routing", "carp", "rural postman")),
    ("Vehicle routing", ("vehicle routing", "vrp", "routing problem", "delivery", "pickup", "last-mile", "fleet", "waste collection")),
    ("Team orienteering / drones", ("orienteering", "drone", "uav", "unmanned aerial")),
    ("Location and network design", ("facility location", "location problem", "location-routing", "hub", "dispersion", "network design", "p-median")),
    ("Production scheduling", ("flow shop", "flowshop", "flow-shop", "job shop", "scheduling", "makespan", "project")),
    ("Packing, loading and cutting", ("packing", "container loading", "loading problem", "cutting stock", "bin packing")),
    ("Finance and insurance", ("portfolio", "financ", "insurance", "asset", "liabilit", "pricing")),
    ("Health care", ("health", "hospital", "patient", "nurse", "medical", "cancer", "home care")),
    ("Marketing and retail", ("product display", "omnichannel", "retail", "marketing")),
    ("Telecommunications and computing", ("telecom", "network", "internet of", "iot", "5g", "wireless", "vehicular", "distributed system", "volunteer", "cloud")),
    ("Supply chain and logistics", ("supply chain", "inventory", "warehouse", "logistic", "storage")),
    ("Robotics", ("robot",)),
    ("Methodology and surveys", ("survey", "classical heuristics", "parameter-free", "transformer", "skewed probability")),
)


def _get_json(url: str, attempts: int = 6) -> dict:
    """GET with exponential back-off (OpenAlex answers 429/401 when it is rate limiting)."""
    for k in range(attempts):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "academic-coursework-bibliography"}), timeout=60) as fh:
                return json.load(fh)
        except urllib.error.HTTPError as err:
            if err.code not in (401, 429, 503) or k == attempts - 1:
                raise
            time.sleep(2.0 * 2**k)
    raise RuntimeError("unreachable")


def fetch_openalex(query: str) -> list[dict]:
    """All works matching the title-and-abstract query, with basic paging (200 per page) and pauses between pages
    (cursor paging is refused by the public endpoint and fast requests are rate-limited)."""
    base = "https://api.openalex.org/works?filter=title_and_abstract.search:" + urllib.parse.quote(query)
    select = "&select=id,doi,title,publication_year,primary_location,abstract_inverted_index,cited_by_count,type"
    works: list[dict] = []
    page = 1
    while True:
        data = _get_json(f"{base}&per-page=200&page={page}{select}")
        works += data["results"]
        if not data["results"] or len(works) >= data["meta"]["count"]:
            return works
        page += 1
        time.sleep(3.0)


def abstract_text(inverted: dict[str, list[int]] | None) -> str:
    if not inverted:
        return ""
    positions = [(p, w) for w, ps in inverted.items() for p in ps]
    return " ".join(w for _, w in sorted(positions))


def classify(text: str) -> str:
    """First area with a keyword that starts a word of the title + abstract (so 'trial' does not match 'industrial')."""
    low = text.lower()
    for area, keys in AREAS:
        if any(re.search(r"\b" + re.escape(k), low) for k in keys):
            return area
    return "Other / methodological"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="query OpenAlex again instead of using the cache")
    args = parser.parse_args()
    if args.refresh or not RAW_JSON.exists():
        RAW_JSON.parent.mkdir(parents=True, exist_ok=True)
        payload = {"query": QUERY, "date": date.today().isoformat(), "works": fetch_openalex(QUERY)}
        RAW_JSON.write_bytes(gzip.compress(json.dumps(payload).encode("utf-8")))
    raw = json.loads(gzip.decompress(RAW_JSON.read_bytes()).decode("utf-8"))
    papers, seen = [], set()
    for w in raw["works"]:
        title = w.get("title") or ""
        text = f"{title} {abstract_text(w.get('abstract_inverted_index'))}"
        if not EXACT.search(text) or title.lower() in seen:
            continue
        seen.add(title.lower())
        venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
        papers.append({"year": w.get("publication_year"), "title": title, "venue": venue, "doi": w.get("doi") or "",
                       "citations": w.get("cited_by_count", 0), "type": w.get("type", ""), "area": classify(text)})
    papers.sort(key=lambda p: (-(p["year"] or 0), p["title"]))
    save_rows_csv(EXERCISE_DIR / "results" / "papers.csv", papers)

    areas = Counter(p["area"] for p in papers)
    table = []
    for area, count in areas.most_common():
        sub = [p for p in papers if p["area"] == area]
        top = max(sub, key=lambda p: p["citations"])
        table.append({"area": area, "papers": count, "share_pct": round(100 * count / len(papers), 1),
                      "first_year": min(p["year"] for p in sub), "citations": sum(p["citations"] for p in sub),
                      "most_cited": f"{top['title']} ({top['year']}, {top['citations']} citations)"})
    save_rows_csv(EXERCISE_DIR / "results" / "areas.csv", table)
    years = Counter(p["year"] for p in papers)
    save_rows_csv(EXERCISE_DIR / "results" / "years.csv", [{"year": y, "papers": years[y]} for y in sorted(years)])

    configure_plot_style()
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ys = sorted(y for y in years if y and y < int(raw["date"][:4]) + 1)
    top_areas = [a for a, _ in areas.most_common(5)]
    bottom = np.zeros(len(ys))
    for k, area in enumerate([*top_areas, "Rest"]):
        vals = np.array([sum(1 for p in papers if p["year"] == y and ((p["area"] == area) if area != "Rest" else p["area"] not in top_areas)) for y in ys])
        ax.bar(ys, vals, bottom=bottom, color=PALETTE[k % len(PALETTE)], label=area)
        bottom += vals
    ax.set_xlabel("Publication year")
    ax.set_ylabel("Papers")
    ax.set_title(f"'Biased randomization' papers in OpenAlex ({len(papers)})")
    ax.legend(fontsize=7, loc="upper left")
    save_figure(fig, EXERCISE_DIR / "figures" / "papers_per_year.png")
    print(f"Query date {raw['date']}: {len(raw['works'])} works retrieved, {len(papers)} match the exact term")
    for r in table:
        print(f"{r['area']:<32} {r['papers']:>4} {r['share_pct']:>5}% first {r['first_year']}")


if __name__ == "__main__":
    main()
