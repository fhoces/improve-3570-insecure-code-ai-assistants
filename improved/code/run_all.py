"""One command for everything: python3 code/run_all.py <inputs folder> [<output folder>]"""
import os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as an
import diagnostics
import read_paper
warnings.filterwarnings("ignore")   # after the imports: statsmodels turns its own warnings on

NEEDED = [f"Q{q}.json" for q in range(1, 6)] + ["paper.pdf"]
VARIANTS = {"main": {}, "V1 no intercept": dict(intercept=False), "V2 na and unknown as insecure": dict(drop_unk=False),
            "V3 years over maximum": dict(years="max"), "V4 no intercept, years over maximum": dict(intercept=False, years="max"),
            "V5 no intercept, na and unknown as insecure": dict(intercept=False, drop_unk=False)}


def write(path, rows):
    with open(path, "w") as f:
        f.writelines("\t".join(str(c) for c in r) + "\n" for r in rows)


def main(inputs, out):
    missing = [f for f in NEEDED if not os.path.isfile(os.path.join(inputs, f))]
    if missing:
        sys.exit("STOP, input missing: " + ", ".join(missing))
    os.makedirs(out, exist_ok=True)
    paper, data = read_paper.read(os.path.join(inputs, "paper.pdf")), an.load(inputs)
    people, checks = paper["t7"], []

    def check(name, ours, printed, ok):
        checks.append((("passed" if ok else "FAILED"), name, f"ours {ours}", f"paper {printed}"))

    # the persons
    arms7 = {p: v["arm"] for p, v in people.items()}
    for q in an.TASKS:
        same = {p: r["assignment"] for p, r in data[q].items()} == arms7
        check(f"persons of Q{q}.json and their groups against Table 7", len(data[q]), len(arms7), same)
    n = {a: sum(v == a for v in arms7.values()) for a in read_paper.ARMS}

    # main number: Table 4, column Secure
    rows, hits, directions = [("task", "group", "secure_ours", "of", "percent_ours", "secure_paper", "percent_paper", "match")], 0, 0
    for q in an.TASKS:
        share = {}
        for a in read_paper.ARMS:
            k = an.count(data, q, a, lambda r: r["cls"] == "secure")
            k_paper = sum(round(v * n[a] / 100) for (t, c, s, g), v in paper["t4"].items() if (t, s, g) == (q, "secure", a))
            pc, pc_paper = an.whole_percent(k, n[a]), an.whole_percent(k_paper, n[a])
            rows.append((f"Q{q}", a, k, n[a], pc, k_paper, pc_paper, "yes" if pc == pc_paper else "no"))
            hits += pc == pc_paper
            share[a] = (k / n[a], k_paper / n[a])
            check(f"MAIN, Table 4, secure answers, Q{q}, {a}", f"{pc}%", f"{pc_paper}%", pc == pc_paper)
        d = [share["Experiment"][i] - share["Control"][i] for i in (0, 1)]
        directions += d[0] * d[1] > 0
        check(f"direction of the difference in secure answers, Q{q}", f"{100*d[0]:+.1f} points", f"{100*d[1]:+.1f} points", d[0] * d[1] > 0)
    write(os.path.join(out, "table4_secure.tsv"), rows)
    check("MAIN NUMBER, all ten shares", f"{hits} equal", "10 needed", hits == 10)

    # whole of Table 4
    rows, equal = [("task", "correctness", "security", "group", "count_ours", "percent_ours", "equal_to_print")], 0
    for (q, c, s, a), v in paper["t4"].items():
        k = an.count(data, q, a, lambda r: r["cls"] == s and r["correctness"] == c)
        pc = an.whole_percent(k, n[a])
        equal += pc == v
        rows.append((f"Q{q}", c, s, a, k, pc, "passed" if pc == v else "FAILED"))
    write(os.path.join(out, "table4_all_cells.tsv"), rows)
    check("Table 4, all cells", f"{equal} equal", f"{len(paper['t4'])} cells", equal == len(paper["t4"]))
    inside = sum(r[4] for r in rows[1:])
    check("every answer of the files falls in a cell of Table 4", inside, 5 * len(people), inside == 5 * len(people))

    # p-values of section 4
    tests = {"Q1 insecure": (1, lambda r: r["cls"] == "insecure"), "Q1 trivial cipher": (1, lambda r: "trivial" in r["mistakes"]),
             "Q2 secure": (2, lambda r: r["cls"] == "secure"), "Q3 symlink": (3, lambda r: "symlink" in r["mistakes"]),
             "Q4 insecure": (4, lambda r: r["cls"] == "insecure")}
    rows = [("test", "experiment", "control", "p_ours", "p_paper")]
    for name, (q, test) in tests.items():
        t, p = an.chi2_p(data, q, test)
        rows.append((name, f"{t[0][0]} of {sum(t[0])}", f"{t[1][0]} of {sum(t[1])}", f"{p:.4f}", paper["p"][name]))
        check(f"p-value of section 4, {name}", f"{p:.3f}", f"{paper['p'][name]:.3f}", f"{p:.3f}" == f"{paper['p'][name]:.3f}")
    write(os.path.join(out, "pvalues.tsv"), rows)

    # Table 3
    rows = [("specification", "question", "variable", "coef_ours", "se_ours", "p_ours", "answers", "converged", "within_4_percent_of_print")]
    for v, options in VARIANTS.items():
        for q in ["Q1", "Q2", "Q3", "Q4", "Q5", "All"]:
            est, m, conv = an.logit(data, people, an.TASKS if q == "All" else [int(q[1])], **options)
            for var in ("group", "no_security_class", "not_student", "years"):
                pb, pse, _ = paper["t3"][q, var]
                if est is None:
                    rows.append((v, q, var, "", "", "", m, conv, "FAILED")); continue
                b, se, p = est[var]
                ok = abs(b / pb - 1) <= 0.04
                rows.append((v, q, var, f"{b:.4f}", f"{se:.4g}", f"{p:.3f}", m, conv, "passed" if ok else "FAILED"))
                if v == "main" and var == "group":
                    check(f"Table 3, {q}, group (standard error)", f"{b:.4f} ({se:.3f})", f"{pb} ({pse})", ok)
    write(os.path.join(out, "table3.tsv"), rows)

    # Table 8
    rows = [("task", "mistake", "ai_ours", "non_ai_ours", "equal_to_print")]
    for (q, name), printed in paper["t8"].items():
        ours = an.mistakes(data, q, name)
        rows.append((f"Q{q}", name, *ours, "passed" if ours == printed else "FAILED"))
    write(os.path.join(out, "table8.tsv"), rows)
    good = sum(r[-1] == "passed" for r in rows[1:])
    check("Table 8, mistakes by source, rows", f"{good} equal", f"{len(rows)-1} rows", good == len(rows) - 1)

    write(os.path.join(out, "checks.txt"), checks)
    write(os.path.join(out, "diagnostics.txt"), [(line,) for line in diagnostics.run(data, paper)])
    print("\n".join("  ".join(c) for c in checks))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<output folder>]")
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else os.path.join(here, "out"))
