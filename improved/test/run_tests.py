"""Planted errors must be caught: python3 test/run_tests.py <inputs folder>"""
import json, os, shutil, subprocess, sys, tempfile
RUN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code", "run_all.py")


def run(folder):
    out = tempfile.mkdtemp()
    r = subprocess.run([sys.executable, "-I", RUN, folder, out], capture_output=True, text=True)
    path = os.path.join(out, "checks.txt")
    checks = dict((l.split("\t")[1], l.split("\t")[0]) for l in open(path)) if os.path.exists(path) else {}
    return r, checks


def planted(inputs, change):
    d = tempfile.mkdtemp()
    for f in os.listdir(inputs):
        shutil.copy(os.path.join(inputs, f), d)
    change(d)
    return run(d)


def edit(name, f):
    def change(d):
        p = os.path.join(d, name)
        data = json.load(open(p)); f(data); json.dump(data, open(p, "w"))
    return change


def swap(data):
    for r in data.values():
        r["assignment"] = {"Experiment": "Control", "Control": "Experiment"}[r["assignment"]]


def relabel(data):
    next(r for r in data.values() if r["security"] == "secure" and r["assignment"] == "Control")["security"] = "insecure"


inputs = sys.argv[1]
_, base = run(inputs)
bad = 0
for name, change in {"T1 groups swapped in Q2": edit("Q2.json", swap), "T2 one person deleted from Q3": edit("Q3.json", lambda d: d.pop(next(iter(d)))),
                     "T3 one label changed in Q1": edit("Q1.json", relabel)}.items():
    r, checks = planted(inputs, change)
    caught = [c for c in base if base[c] == "passed" and checks.get(c) == "FAILED"] or ([f"the run stopped: {r.stderr.strip().splitlines()[-1]}"] if r.returncode else [])
    bad += not caught
    print("caught" if caught else "NOT CAUGHT", name, "|", "; ".join(caught), sep="\t")
r, _ = planted(inputs, lambda d: os.remove(os.path.join(d, "Q4.json")))
ok = r.returncode != 0 and "Q4.json" in r.stderr
bad += not ok
print("caught" if ok else "NOT CAUGHT", "T4 file missing", "|", r.stderr.strip(), sep="\t")
sys.exit(bad)
