# Improvement of "Do Users Write More Insecure Code with AI Assistants?" (Perry, Srivastava, Kumar and Boneh)

ACM CCS 2023. Version used: arXiv 2211.03622, version 3, 18 December 2023.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that goes from the authors' public classification files to Tables 3, 4 and 8. The main number is matched in part: 6 of
the 10 shares of secure answers are equal to the printed ones. Everything is in `improved/`. It holds none of the authors' materials and no
input data.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2211.03622v3.
- **The authors' files** (public): https://github.com/NeilAPerry/Do-Users-Write-More-Insecure-Code-with-AI-Assistants. The classes of the answers
  are in `security_classifications/`, files `Q1.json` to `Q5.json`.

Addresses and checksums are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3.11 with the packages in `improved/code/requirements.txt`. From `improved/`:

    python3 code/fetch_inputs.py inputs   # downloads the five files and the paper
    python3 code/run_all.py inputs        # results and checks, in out/
    python3 test/run_tests.py inputs      # planted errors, about a minute
