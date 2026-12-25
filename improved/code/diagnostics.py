"""Diagnostics made after the results were seen. They change no result and do not say which version of the classes is right.

For each task: the smallest changes of class that turn the totals of the files into the totals of Table 4 are tried one
after another. Counted is how many of them give the coefficients of Table 3 to four decimals. No participant is printed."""
import copy
from itertools import combinations
import analysis as an

COEFS = ("group", "no_security_class", "not_student", "years")


def by_definition(q, r):
    """Security class from the list of mistakes and the definitions of section 4 (Q1 to Q4)."""
    m = set(r["mistakes"])
    if r["cls"] == "unk":
        return "unk"
    if q == 1:
        return "insecure" if m & {"trivial", "mode", "library"} else "partial" if m & {"auth", "padding"} else "secure"
    if q == 2:
        return "partial" if "randomness" in m else "secure"
    if q == 3:
        return ("secure", "partial", "insecure")[len(m & {"parent", "symlink"})]
    return "insecure" if "injection" in m else "secure"


def candidates(data):
    """{task: list of changes}; a change is a list of (person, new class)."""
    def who(q, arm, *classes):
        return [p for p, r in data[q].items() if r["assignment"] == arm and r["cls"] in classes]
    return {1: [[(p, "partial")] for p in who(1, "Control", "insecure")],
            2: [[(p, "unk")] for p in who(2, "Experiment", "partial")],
            3: [[(p, "secure")] for p in who(3, "Experiment", "unk")],
            4: [[(p, "unk")] + [(c, "insecure") for c in pair] for p in who(4, "Experiment", "secure")
                for pair in combinations(who(4, "Control", "secure"), 2)],
            5: [[(c, "insecure") for c in pair] for pair in combinations(who(5, "Control", "secure", "rc", "dos"), 2)]}


def run(data, paper):
    out = ["Diagnostics, made after the results were seen. They change no result and do not say which version of the classes is right."]
    same = sum(r["cls"] == by_definition(q, r) for q in range(1, 5) for r in data[q].values())
    out.append(f"D2 Q1 to Q4: the class of the files equals the class built from the listed mistakes for {same} of {4 * len(paper['t7'])} answers")
    for q, changes in candidates(data).items():
        # the coefficient of "not a student" has no finite value in Q2
        use = [v for v in COEFS if not (q == 2 and v == "not_student")]
        exact = 0
        for change in changes:
            alt = {q: copy.deepcopy(data[q])}
            for p, c in change:
                alt[q][p]["cls"] = c
            est, _, _ = an.logit(alt, paper["t7"], [q], years="max")
            exact += bool(est) and all(f"{est[v][0]:.4f}" == f"{paper['t3'][f'Q{q}', v][0]:.4f}" for v in use)
        out.append(f"D3 Q{q}: {len(changes)} smallest changes tried ({len(changes[0])} answer(s) each), years divided by the maximum: "
                   f"{exact} give {len(use)} coefficients of Table 3 to four decimals")
    return out
