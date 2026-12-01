"""How popular is a first name in the US, and is it going up or down?

Uses the Social Security baby name files (one yobYYYY.txt per year since 1880).
Put names.zip from https://www.ssa.gov/oact/babynames/limits.html next to this
file, or unzip it into a folder called names/.

    python name_stats.py Alexa
    python name_stats.py Jordan M
"""

import argparse
import io
import pathlib
import sys
import zipfile

HERE = pathlib.Path(__file__).resolve().parent


def year_files(data):
    """Yields (year, lines) for every yobYYYY.txt in a zip or a folder."""
    if data.suffix == ".zip":
        with zipfile.ZipFile(data) as z:
            for f in sorted(z.namelist()):
                if f.startswith("yob") and f.endswith(".txt"):
                    yield int(f[3:7]), io.TextIOWrapper(z.open(f), encoding="utf-8")
    else:
        for f in sorted(data.glob("yob*.txt")):
            yield int(f.stem[3:]), open(f, encoding="utf-8")


def find_data(given):
    if given:
        return pathlib.Path(given)
    for p in (HERE / "names.zip", HERE / "names"):
        if p.exists():
            return p
    sys.exit("Can't find the data. Download names.zip from "
             "https://www.ssa.gov/oact/babynames/limits.html and put it next to name_stats.py")


def load(data, name):
    """For each year and sex: how many babies got the name, its rank, and the total babies.
    Also returns the first and last year in the files."""
    rows, years = {}, []
    for year, lines in year_files(data):
        years.append(year)
        counts = {"F": [], "M": []}
        mine = {}
        with lines:
            for line in lines:
                n, s, c = line.strip().split(",")
                counts[s].append(int(c))
                if n.lower() == name.lower():
                    mine[s] = (n, int(c))
        for s, (spelled, c) in mine.items():
            # rank like the SSA does it: 1 + how many names had more babies
            rank = 1 + sum(1 for x in counts[s] if x > c)
            rows[(year, s)] = {"name": spelled, "n": c, "rank": rank, "total": sum(counts[s])}
    if not years:
        sys.exit(f"No yobYYYY.txt files in {data}")
    return rows, min(years), max(years)


def share(r):
    return r["n"] / r["total"]


def change(rows, sex, a, b):
    """How much more or less popular the name got from year a to year b, as a fraction.
    Popular means its share of all babies of that sex, so a baby boom or bust doesn't count."""
    if (a, sex) not in rows or (b, sex) not in rows:
        return None
    return share(rows[(b, sex)]) / share(rows[(a, sex)]) - 1


def pct(x):
    return f"{abs(x) * 100:,.0f}% {'more' if x > 0 else 'less'} popular"


def verdict(name, yearly):
    if yearly > 0.10:
        return f"{name} is getting more popular, and fast."
    if yearly > 0.02:
        return f"{name} is getting more popular."
    if yearly >= -0.02:
        return f"{name} is holding steady."
    if yearly >= -0.10:
        return f"{name} is getting less popular."
    return f"{name} is getting less popular, and fast."


def main():
    ap = argparse.ArgumentParser(description="Popularity of a first name in US Social Security records.")
    ap.add_argument("name")
    ap.add_argument("sex", nargs="?", choices=["F", "M", "f", "m"], help="F or M (default: whichever is more common)")
    ap.add_argument("--data", help="names.zip or a folder of yobYYYY.txt files")
    args = ap.parse_args()

    rows, start, end = load(find_data(args.data), args.name)
    if not rows:
        print(f"No {args.name} in the records. A name only shows up in a year when at least 5 babies got it.")
        return

    if args.sex:
        sex = args.sex.upper()
    else:
        totals = {s: sum(r["n"] for (y, s2), r in rows.items() if s2 == s) for s in "FM"}
        sex = max(totals, key=totals.get)
    mine = {y: r for (y, s), r in rows.items() if s == sex}
    if not mine:
        print(f"No {'girls' if sex == 'F' else 'boys'} called {args.name} in the records.")
        return
    name = next(iter(mine.values()))["name"]
    who = "girls" if sex == "F" else "boys"

    print(f"{name} ({who}), US Social Security records {start}-{end}")
    print()
    if end in mine:
        r = mine[end]
        print(f"In {end}: {r['n']:,} babies, ranked {r['rank']:,}")
    else:
        y = max(mine)
        print(f"Not in {end}. Last seen in {y}, when {mine[y]['n']:,} babies got it")
    best = min(mine, key=lambda y: (mine[y]["rank"], y))
    if end in mine and mine[end]["rank"] == mine[best]["rank"]:
        print("That's the highest it has ever ranked" + (f" (first got there in {best})" if best != end else ""))
    else:
        print(f"Most popular in {best}: ranked {mine[best]['rank']:,} with {mine[best]['n']:,} babies")
    print(f"First on record: {min(mine)}")

    for span in (10, 5):
        c = change(rows, sex, end - span, end)
        if c is not None:
            print(f"Last {span} years: {pct(c)} ({mine[end - span]['n']:,} babies in {end - span}, {mine[end]['n']:,} in {end})")

    c5 = change(rows, sex, end - 5, end)
    if c5 is not None:
        yearly = (1 + c5) ** (1 / 5) - 1
        if abs(yearly) < 0.005:
            print("That's barely any change from year to year.")
        else:
            print(f"That's about {abs(yearly) * 100:.0f}% {'up' if yearly > 0 else 'down'} a year.")
        print(verdict(name, yearly))
    elif end in mine:
        print(f"{name} is new: it wasn't in the records in {end - 5}.")
    else:
        print(f"{name} has dropped out of the records.")

    other = "M" if sex == "F" else "F"
    if (end, other) in rows:
        print(f"(Also given to {rows[(end, other)]['n']:,} {'boys' if other == 'M' else 'girls'} in {end}.)")


if __name__ == "__main__":
    main()
