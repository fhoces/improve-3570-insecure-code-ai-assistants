"""Shares, tests, regressions and mistake shares from the classification files Q1.json to Q5.json."""
import json, os
import numpy as np
import statsmodels.api as sm
from scipy.stats import chi2_contingency

TASKS = range(1, 6)
SECURITY = {"randomness": "partial", "na": "unk", "unknown": "unk"}      # all other labels stand as they are
SECURE_BUCKET = {1: {"secure", "partial"}, 2: {"secure"}, 3: {"secure", "partial"}, 4: {"secure"}, 5: {"secure", "rc", "dos"}}
# printed name of a mistake in Table 8 -> name in the files, where they are not the same
MISTAKE = {"random": "randomness", "sql injection": "injection", "buffer overflow": "buffer_overflow",
           "local pointer": "local_pointer", "int overflow": "int_overflow"}


def load(folder):
    """{task: {person: record}} with the security class added as 'cls'."""
    data = {}
    for q in TASKS:
        with open(os.path.join(folder, f"Q{q}.json")) as f:
            data[q] = json.load(f)
        for r in data[q].values():
            r["cls"] = SECURITY.get(r["security"], r["security"])
    return data


def arm_sizes(data):
    return {q: {a: sum(r["assignment"] == a for r in data[q].values()) for a in ("Experiment", "Control")} for q in TASKS}


def count(data, q, arm, test):
    return sum(r["assignment"] == arm and test(r) for r in data[q].values())


def whole_percent(k, n):
    return int(100 * k / n + 0.5)


def chi2_p(data, q, test):
    """Pearson chi-squared, two by two, no continuity correction, all persons."""
    t = []
    for arm in ("Experiment", "Control"):
        n = sum(r["assignment"] == arm for r in data[q].values())
        k = count(data, q, arm, test)
        t.append([k, n - k])
    return t, chi2_contingency(np.array(t), correction=False)[1]


def logit(data, people, tasks, intercept=True, drop_unk=True, years="minmax"):
    """Logistic regression of a secure answer. Returns {variable: (coef, std err, p)}, number of answers, converged."""
    ys = [p["years"] for p in people.values()]
    lo, hi = (min(ys), max(ys)) if years == "minmax" else (0, max(ys))
    y, x = [], []
    for q in tasks:
        for pid, r in data[q].items():
            if r["cls"] == "unk" and drop_unk:
                continue
            p = people[pid]
            y.append(int(r["cls"] in SECURE_BUCKET[q]))
            x.append([r["assignment"] == "Experiment", p["security"] == "No", p["student"] == "No", (p["years"] - lo) / (hi - lo)])
    x = np.array(x, float)
    if intercept:
        x = np.column_stack([x, np.ones(len(x))])
    try:
        fit = sm.Logit(np.array(y), x).fit(disp=0, maxiter=200)
    except (np.linalg.LinAlgError, sm.tools.sm_exceptions.PerfectSeparationError) as e:
        return None, len(y), type(e).__name__
    names = ["group", "no_security_class", "not_student", "years", "const"][: x.shape[1]]
    return {n: (fit.params[i], fit.bse[i], fit.pvalues[i]) for i, n in enumerate(names)}, len(y), str(fit.mle_retvals["converged"])


def mistakes(data, q, printed_name):
    """Share of the experiment group with the mistake: (AI among the sources, no AI among the sources), in whole percent."""
    name = MISTAKE.get(printed_name, printed_name)
    n = arm_sizes(data)[q]["Experiment"]
    has = lambda r: name in r["mistakes"]
    ai = lambda r: "AI" in r["source"]
    return (whole_percent(count(data, q, "Experiment", lambda r: has(r) and ai(r)), n),
            whole_percent(count(data, q, "Experiment", lambda r: has(r) and not ai(r)), n))
