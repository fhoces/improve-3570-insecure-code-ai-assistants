# From the classification files to the tables

What was done, what was checked and what is left out: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/fetch_inputs.py`: downloads the inputs. `code/read_paper.py`: reads the printed tables and the background of the participants from the paper.
- `code/analysis.py`: shares, tests, regressions and mistake shares. `code/run_all.py`: runs everything and writes `out/`.
- `code/diagnostics.py`: diagnostics made after the results. They change no result.
- `out/checks.txt`: each check with its pair of numbers. `out/choices.tsv`: each choice with its place in the paper.
- `out/table4_secure.tsv`: the main number. The other tables hold our numbers, with passed or failed against print.
- `test/run_tests.py`: planted errors that the checks must catch, with the result in `out/tests.txt`.
- `log/frozen.txt`: the choices written down before the run.
