"""Verify the dated SenSa study offline. Use --live to compare the organizer's current row."""

import argparse
import csv
import hashlib
import math
from html.parser import HTMLParser
from pathlib import Path
from statistics import median
import urllib.request

ROOT = Path(__file__).resolve().parent


def check(ok, label):
    if not ok:
        raise ValueError(label)


def data(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def integrity():
    for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        expected, name = line.split("  ", 1)
        path = (ROOT / name).resolve(strict=True)
        check(path.is_relative_to(ROOT), name)
        check(hashlib.sha256(path.read_bytes()).hexdigest() == expected, name)


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.row = self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cell = []

    def handle_data(self, text):
        if self.cell is not None:
            self.cell.append(text)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None and self.tables:
            self.tables[-1].append(self.row)
            self.row = None


def online():
    parser = Tables()
    req = urllib.request.Request(URL, headers={"User-Agent": "SenSa-results-check/1.0"})
    with urllib.request.urlopen(req, timeout=20) as response:
        parser.feed(response.read().decode("utf-8"))
    matches = [(table, row) for table in parser.tables for row in table[1:]
               if row and row[0].split()[:1] == ["SenSa"] and table[0] == HEADER]
    check(len(matches) == 1, "Check the live table format or entry name")
    table, row = matches[0]
    observed = [float(x.rstrip("%")) for x in row[1:]]
    check(observed == [float(x) for x in data("results.csv")[0].values()],
          "The live row differs from the dated snapshot")
    scores = [[float(x.rstrip("%")) for x in r[1:]] for r in table[1:]]
    check(all(len(x) == len(observed) for x in scores), "Changed table structure")
    print("Live SenSa row matches all published values.")
    return scores


URL = "https://orbia-bench.github.io/"
HEADER = ["Model", "Overall", "Control", "Quality", "Input preservation", "Persistence",
          "3D consistency", "Stability", "Reach%", "Tail quality"]


def verify(live):
    integrity()
    result, = data("results.csv")
    tiers = data("dimensions.csv")
    standings = data("standing.csv")
    keys = list(result)[:7]
    check([x["measure"] for x in tiers] == keys[1:], "dimension order")
    check([x["measure"] for x in standings] == keys, "standing order")
    weights = [int(x["weight_pct"]) for x in tiers]
    check(weights == [25, 25, 10, 10, 10, 20], "v1.1 weights")
    overall = math.prod(float(result[k]) ** (w/100) for k, w in zip(keys[1:], weights))
    check(round(overall, 2) == float(result["overall"]), "rounded overall")
    print(f"Published components give {overall:.5f}, rounded to {overall:.2f}.")
    rows = online() if live else None
    for j, row in enumerate(standings):
        k = row["measure"]
        value = float(result[k])
        n = sum(int(row[key]) for key in ["higher", "equal", "lower"])
        check(n == 35 and int(row["equal"]) == 1, k)
        rank = 1 + int(row["higher"])
        print(f"{k}: {value:.2f}, rank {rank}/{n}, "
              f"gap to median {value - float(row['median']):+.2f}")
        if rows is not None:
            v = [r[j] for r in rows]
            higher = sum(x > value for x in v)
            print(f"  Current rank {1+higher}/{len(v)}, median {median(v):.2f}")
            if (higher, v.count(value), len(v), median(v)) != (
                    rank - 1, int(row["equal"]), n, float(row["median"])):
                print("  The comparison group has changed since publication.")

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--live", action="store_true", help="Read the public leaderboard over HTTPS")
    verify(cli.parse_args().live)
