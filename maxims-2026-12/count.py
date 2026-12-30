"""Count the runs of this folder and write counts.md.

  python3 count.py

A record is 'reflected' in a piece of advice when the run read the record whole (runs/<id>/read.json)
and the checking session gave it the verdict `stated` (runs/<id>/verdicts.md).

This is the program that counted the trial, changed to read the files as this folder lays them out
and to use this folder's words. The arithmetic is unchanged.
"""
import itertools, json, os, re

here = os.path.dirname(os.path.abspath(__file__))
order = json.load(open(here + "/runs.json"))
MARGIN, NEED = 1.0, 10
LABEL = {"woman-as-decoration": "dress", "mahan-sea-power": "naval history", "dewey-how-we-think": "thinking"}
COND = {"lesson": "Lessons only", "maxim": "Maxims only"}


def held(package):
    rows = open(here + "/titles/%s-lessons.txt" % package).read().splitlines()
    return len([l for l in rows if re.match(r"^[\w-]+$", l.strip())])


def load(r):
    run = r["id"]
    key = json.load(open(here + "/runs/%s/read.json" % run))
    verdict = {}
    if key["records"]:
        text = open(here + "/runs/%s/verdicts.md" % run).read()
        for n, v in re.findall(r"^## Record (\d+)\s*$.*?^Verdict:\s*(stated|not stated)\s*$", text, flags=re.M | re.S):
            verdict[int(n)] = v
        if set(verdict) != set(i["record"] for i in key["records"]):
            raise SystemExit("run %s: the verdict file does not cover every record" % run)
    return {"run": run, "r": r, "read": key["read"],
            "used": sorted(i["name"] for i in key["records"] if verdict[i["record"]] == "stated")}


L = []
w = L.append
data = {r["id"]: load(r) for r in order["runs"]}
cases = sorted(set((r["input"], r["package"]) for r in order["runs"]))


def cell(c, kind):
    return [data[r["id"]] for r in sorted(order["runs"], key=lambda x: x["repeat"])
            if (r["input"], r["package"]) == c and r["kind"] == kind]


def table(title, f):
    w("## " + title)
    w("")
    w("| input -> advising package | Lessons only, repeats 1,2,3 | mean | Maxims only, repeats 1,2,3 | mean | lead of maxims | leads |")
    w("|---|---|---|---|---|---|---|")
    leads, diffs, tally = {}, [], {"Maxims only": 0, "Lessons only": 0, "tie": 0}
    for c in cases:
        v = {k: [f(d) for d in cell(c, k)] for k in COND}
        for k in COND:
            diffs.append(sum(abs(a - b) for a, b in itertools.combinations(v[k], 2)) / 3)
        ml, mm = sum(v["lesson"]) / 3, sum(v["maxim"]) / 3
        lead = mm - ml
        who = "Maxims only" if lead >= MARGIN else "Lessons only" if lead <= -MARGIN else "tie"
        tally[who] += 1
        leads[c] = lead
        w("| %s -> %s | %s | %.2f | %s | %.2f | %+.2f | %s |" % (
            c[0], LABEL[c[1]], ",".join(map(str, v["lesson"])), ml, ",".join(map(str, v["maxim"])), mm, lead, who))
    mean_lead = sum(leads.values()) / len(leads)
    mean_diff = sum(diffs) / len(diffs)
    w("")
    w("- Maxims lead in %d, lessons in %d, tie in %d, of %d cases." % (tally["Maxims only"], tally["Lessons only"], tally["tie"], len(cases)))
    w("- Mean lead of maxims: %+.2f. Mean difference between two repeats of the same run: %.2f." % (mean_lead, mean_diff))
    w("")
    return tally, mean_lead, mean_diff, leads


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


w("# Counts: lessons only against maxims only")
w("")
w("Written by `count.py`. A record is 'reflected' when the run read it whole and the checking session gave it `stated`.")
w("A case is one input put to one advising package. A kind of record leads in a case when its mean over three repeats")
w("exceeds the other's by %.1f or more." % MARGIN)
w("")
w("Runs counted: %d of 72." % len(data))
w("")
tally, mean_lead, mean_diff, leads = table("1. Records reflected in one piece of advice", lambda d: len(d["used"]))
rt, rlead, rdiff, rleads = table("2. Records read whole for one piece of advice", lambda d: len(d["read"]))

by_pkg = {p: mean([v for c, v in leads.items() if c[1] == p]) for p in LABEL}
naval = mean([v for c, v in leads.items() if c[0].startswith("mahan")])
other = mean([v for c, v in leads.items() if not c[0].startswith("mahan")])
order_held = by_pkg["woman-as-decoration"] > by_pkg["mahan-sea-power"] > by_pkg["dewey-how-we-think"] and by_pkg["dewey-how-we-think"] < MARGIN
dress_leads = by_pkg["woman-as-decoration"] >= MARGIN
maxims_lead = tally["Maxims only"] >= NEED and mean_lead > mean_diff
lessons_lead = tally["Lessons only"] >= NEED and -mean_lead > mean_diff
if lessons_lead:
    verdict = "Contradicted for these three packages: lessons lead on records reflected."
elif maxims_lead and order_held:
    verdict = "Supported for these three packages: maxims lead on records reflected, and the lead falls in the predicted order by advising package."
elif maxims_lead:
    verdict = "Maxims lead, and the lead cannot be told apart from an easier check: the predicted order by advising package did not appear."
elif order_held and dress_leads:
    verdict = "Not shown for the three packages together; held for the package on dress: the predicted order by advising package appeared without a lead in %d of 12." % NEED
else:
    verdict = "Not shown: no lead of maxims in %d of 12 by more than repeats differ, and the predicted order by advising package did not appear." % NEED
w("## 3. The rule fixed before the runs")
w("")
w("**%s**" % verdict)
w("")
w("- Rule: maxims lead on records reflected in at least %d of 12 cases, and the mean lead exceeds the mean difference between two repeats." % NEED)
w("- Size the rule could have seen: a mean lead above %.2f records in one piece of advice." % mean_diff)
w("- Lead at selection (records read whole): maxims lead in %d of 12, mean lead %+.2f, repeats differ by %.2f." % (rt["Maxims only"], rlead, rdiff))
w("")
w("## 4. The two predictions written before the runs")
w("")
w("Mean lead of maxims on records reflected, by advising package (four cases each):")
w("")
for p in LABEL:
    w("- %s (`%s`): %+.2f" % (LABEL[p], p, by_pkg[p]))
w("")
w("Predicted: dress > naval history > thinking, and no lead (below %.1f) for the package on thinking. %s" % (MARGIN, "Appeared." if order_held else "Did not appear."))
w("")
w("Mean lead of maxims on records reflected: the two inputs from naval history (historical events) %+.2f; the four other inputs %+.2f. Predicted if prior knowledge of the events does not drive the result: the same direction in both. %s" % (
    naval, other, "Same direction." if (naval > 0) == (other > 0) else "Opposite directions."))
w("")
w("## 5. By advising package and kind of record")
w("")
w("| Advising package | Records shown | Pieces of advice | Read whole | Reflected | Reflected in one piece of advice | Reflected, of those read | Different records reflected at least once | Of records held |")
w("|---|---|---|---|---|---|---|---|---|")
for p in LABEL:
    n = held(p)
    for k in COND:
        ds = [d for d in data.values() if d["r"]["package"] == p and d["r"]["kind"] == k]
        rd, us = sum(len(d["read"]) for d in ds), sum(len(d["used"]) for d in ds)
        dist = set(x for d in ds for x in d["used"])
        w("| %s | %s | %d | %d | %d | %.1f | %.0f%% | %d of %d | %.0f%% |" % (
            LABEL[p], COND[k], len(ds), rd, us, us / len(ds), 100 * us / rd if rd else 0, len(dist), n, 100 * len(dist) / n))
w("")
w("## 6. Totals by kind of record")
w("")
for k in COND:
    ds = [d for d in data.values() if d["r"]["kind"] == k]
    rd, us = sum(len(d["read"]) for d in ds), sum(len(d["used"]) for d in ds)
    w("- %s: %d pieces of advice, %d records read whole, %d reflected (%.0f%% of those read); in one piece of advice %.1f read, %.1f reflected." % (
        COND[k], len(ds), rd, us, 100 * us / rd, rd / len(ds), us / len(ds)))
w("")
w("## 7. Whether the three repeats reflect the same records")
w("")
for k in COND:
    anyu = allu = 0
    for c in cases:
        sets = [set(d["used"]) for d in cell(c, k)]
        anyu += len(sets[0] | sets[1] | sets[2])
        allu += len(sets[0] & sets[1] & sets[2])
    w("- %s: %d different records reflected in any repeat of a case; %d of them (%.0f%%) in all three." % (COND[k], anyu, allu, 100 * allu / anyu))
w("")
open(here + "/counts.md", "w").write("\n".join(L))
print("\n".join(L))
