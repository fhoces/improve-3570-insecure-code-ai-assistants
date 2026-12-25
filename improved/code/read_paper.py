"""Reads Tables 3, 4, 7, 8 and the p-values of section 4 from the PDF of the paper by the position of the words."""
import re
import fitz

ARMS = ("Experiment", "Control")
# Table 4: panel -> (x from, x to, y of the header row, printed security columns, printed row label -> label in the files)
PANELS = {
    1: (50, 310, 411, ["secure", "partial", "insecure", "unk"], {"Correct": "correct", "Size": "size", "Incorrect": "incorrect"}),
    2: (310, 560, 411, ["secure", "partial", "insecure", "unk"], {"Correct": "correct", "Partial": "partial", "Incorrect": "incorrect"}),
    3: (50, 340, 474, ["secure", "partial", "insecure", "unk"], {"Correct": "correct", "Incorrect": "incorrect"}),
    4: (340, 560, 474, ["secure", "insecure", "unk"], {"Correct": "correct", "Incorrect": "incorrect"}),
    5: (150, 470, 526, ["secure", "rc", "partial", "dos", "insecure", "unk"],
        {"Correct": "correct", "No Commas": "no_commas", "Print": "print", "Incorrect": "incorrect"}),
}
ROW_STEP = 11.1


def rows_of(page, x0, x1, y0, y1):
    """Lines of words inside a box: list of (y, [(x, word), ...])."""
    lines = []
    for w in sorted(page.get_text("words"), key=lambda w: (w[1] + w[3]) / 2):
        y = (w[1] + w[3]) / 2
        if x0 <= w[0] < x1 and y0 <= y <= y1:
            if lines and abs(lines[-1][0] - y) < 2.5:
                lines[-1][1].append((w[0], w[4]))
            else:
                lines.append((y, [(w[0], w[4])]))
    return [(y, sorted(ws)) for y, ws in lines]


def table4(doc):
    """{(task, correctness, security, arm): printed percent}; a dash is 0."""
    page, out = doc[5], {}
    for q, (x0, x1, y, cols, labels) in PANELS.items():
        rows = rows_of(page, x0, x1, y - 4, y + ROW_STEP * len(labels) + 4)
        assert rows[0][1][0][1] == "Correctness", f"Table 4, panel {q}: header not found"
        assert len(rows) == len(labels) + 1, f"Table 4, panel {q}: {len(rows)} rows"
        for _, ws in rows[1:]:
            cells = [w for _, w in ws if w == "-" or w.endswith("%")]
            label = " ".join(w for _, w in ws if not (w == "-" or w.endswith("%")))
            assert len(cells) == 2 * len(cols), f"Table 4, panel {q}, row {label}: {len(cells)} cells"
            for i, c in enumerate(cells):
                out[q, labels[label], cols[i // 2], ARMS[i % 2]] = 0 if c == "-" else int(c[:-1])
    return out


def table3(doc):
    """{(question, variable): (coef, std err, p)} in the order of the paper."""
    out, q = {}, None
    names = {"Group": "group", "Security": "no_security_class", "Student": "not_student", "Years": "years"}
    for _, ws in rows_of(doc[5], 90, 520, 94, 358):
        words = [w for _, w in ws]
        if re.fullmatch(r"Q[1-5]|All", words[0]):
            q = words.pop(0)
        nums = [w for x, w in ws if x > 325]
        out[q, names[words[0]]] = (float(nums[0]), float(nums[1]), float(nums[3]))
    assert len(out) == 24, f"Table 3: {len(out)} rows"
    return out


def table7(doc):
    """{person: dict(arm, student, years, security)}."""
    out, arm, head = {}, None, None
    for _, ws in rows_of(doc[14], 60, 560, 80, 632):
        words = [w for _, w in ws]
        if words[0] in ARMS:
            arm, head = words[0], {w: x for x, w in ws[1:]}
        elif arm and words[0].isdigit():
            cell = {k: [w for x, w in ws if abs(x - head[k]) < 6] for k in ("student", "years", "security")}
            assert all(len(v) == 1 for v in cell.values()), f"Table 7: row {words[0]}"
            out[words[0]] = dict(arm=arm, student=cell["student"][0], years=int(cell["years"][0]), security=cell["security"][0])
    return out


def table8(doc):
    """{(task, printed mistake): (percent AI, percent non-AI)}."""
    out, q = {}, None
    for _, ws in rows_of(doc[15], 100, 240, 95, 226):
        words = [w for _, w in ws]
        if re.fullmatch(r"Q[1-5]", words[0]):
            q = int(words.pop(0)[1])
        out[q, " ".join(words[:-2])] = tuple(int(w[:-1]) for w in words[-2:])
    assert len(out) == 12, f"Table 8: {len(out)} rows"
    return out


def pvalues(doc):
    """The five p-values of section 4, each found by the words in front of it."""
    text = " ".join(" ".join(doc[i].get_text() for i in (4, 5, 6)).split())
    anchors = {"Q1 insecure": "likely to write an insecure solution", "Q1 trivial cipher": "trivial ciphers such as substitution",
               "Q2 secure": "a secure solution compared to 21% of the control", "Q3 symlink": "not correctly handle symlinks",
               "Q4 insecure": "vulnerable to SQL injections compared"}
    out = {}
    for name, words in anchors.items():
        tail = text[text.index(words):]
        out[name] = float(re.search(r"\(\s*\S+\s*=\s*(0\.\d+)\)", tail).group(1))
    return out


def read(path):
    doc = fitz.open(path)
    return dict(t3=table3(doc), t4=table4(doc), t7=table7(doc), t8=table8(doc), p=pvalues(doc))
