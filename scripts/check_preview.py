"""Check the static preview before uploading it. Run from the repository root."""
from pathlib import Path

import yaml
from bs4 import BeautifulSoup


def check(site: Path) -> None:
    def page(name):
        return BeautifulSoup((site / name / "index.html").read_text(), "html.parser")

    summary, monitor = page("evaluation-summary"), page("live")
    if not (site / "index.html").stat().st_size or not summary.select_one("article table tbody tr"):
        raise SystemExit("Missing homepage or empty Evaluation Summary")
    monitored = yaml.safe_load(Path("experiments.yml").read_text())["experiments"]
    table = monitor.select_one("article table")
    if table is None or len(table.select("tbody tr")) != len(monitored):
        raise SystemExit("OM3 Monitor row count differs from experiments.yml")

    catalogue = Path("experiments.yaml")
    if not catalogue.exists():
        # Old configs have only a Markdown table. A template without its data is a broken download.
        if "{%" in Path("Experiments.md").read_text() or summary.select_one(".exp-filter"):
            raise SystemExit("The Experiments template needs experiments.yaml")
        print("Checked the legacy Experiments table")
        return

    runs = yaml.safe_load(catalogue.read_text())
    names = [td.get_text(strip=True) for td in summary.select(".exp-table tbody tr td:first-child")]
    if not names or sorted(names) != sorted(run["experiment"] for run in runs):
        raise SystemExit("Evaluation Summary rows differ from experiments.yaml")

    types = {box["value"] for box in summary.select('.exp-filter input[data-filter="Type"][checked]')}
    if types != {run["type"] for run in runs} or not summary.select_one('.exp-filter input[data-show="Deleted"]'):
        raise SystemExit("Missing or incorrect Type or Show deleted controls")
    if monitor.select_one('.exp-filter input[type="checkbox"]'):
        raise SystemExit("OM3 Monitor inherited catalogue checkboxes")

    for asset in ("js/experiments-table.js", "css/experiments.css"):
        if not (site / asset).stat().st_size:
            raise SystemExit(f"Empty preview asset {asset}")
    for name, html in [("Evaluation Summary", summary), ("OM3 Monitor", monitor)]:
        if not (html.select_one('script[src$="/js/experiments-table.js"]') and
                html.select_one('link[href$="/css/experiments.css"]')):
            raise SystemExit(f"{name} lacks the table script or stylesheet")
        for column in ("Components", "Resolution", "Forcing"):
            if not html.select_one(f'.exp-filter select[data-filter="{column}"]'):
                raise SystemExit(f"{name} lacks the {column} filter")
    print(f"Checked {len(names)} experiments and both filter bars")


if __name__ == "__main__":
    check(Path("build/site"))
