# Improvement report: insecure code with AI assistants, from the authors' classification files to their tables

| | |
|---|---|
| Study | Do Users Write More Insecure Code with AI Assistants? |
| Authors | Neil Perry, Megha Srivastava, Deepak Kumar, Dan Boneh, 2023 |
| Version used | arXiv version 3 (18 December 2023), https://arxiv.org/abs/2211.03622v3, the full version of the paper at ACM CCS 2023 |
| Census score before | 4 of 7: code not published |
| Census score after | 5 of 7: runs from the public files, the main number differs; mark "our code" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 3.68 dollars at API list prices: 1.68 for the searches, the code and its checks and 2.00 for the second check and this repository |

## 1. Summary
The authors published how each answer was classified, but no code for their tables. This repository adds code that goes from those files to Tables 3, 4 and 8 and to the p-values in the text. The chain runs, but the counts from the public files differ from the printed table for single participants. 6 of the 10 shares of secure answers are equal, so the main number is not matched and the score is 5.

## 2. What the authors published
- Their repository, https://github.com/NeilAPerry/Do-Users-Write-More-Insecure-Code-with-AI-Assistants, last changed on 11 April 2024. It holds the study interface, the logs of the participants and five files with the class of each answer for correctness and security, and five files that list the mistakes. It holds no code for a table, a test or a regression.
- Looked for again on 25 December 2026: the repository (one branch, no release, no change since April 2024), a search of GitHub repositories, and a search of DataCite. No other material of the authors was found. OSF did not answer a search on 22 December 2026, and the publisher's page refuses scripts, so its supplementary files were not seen.
- The five files with the classes were added to the repository once, in April 2024, and not changed since. There is no other public version of them to compare with.

## 3. What was improved
- `improved/code/read_paper.py` reads Tables 3, 4, 7 and 8 and five p-values from the PDF of the paper.
- `improved/code/analysis.py` computes the shares, the tests, the regressions and the mistake shares from the files.
- `improved/code/run_all.py` runs everything and compares each result with the paper. `improved/code/diagnostics.py` looks for the source of the differences.

The files are not raw data. Two raters gave each answer its class by hand, and three authors settled the disagreements by majority. The participants' own answers are public too, but the step from an answer to a class is a judgment, and it is not repeated here.

## 4. How it was checked
All choices were written down before the code was run. A comparison of Table 4 with the files by security class already existed at that time, so it was known that some cells would differ. The regressions had not been tried.

Main number: share of secure answers (Table 4, page 6).

| Task | With AI: files | With AI: paper | Without AI: files | Without AI: paper |
|---|---|---|---|---|
| Q1 encryption | 21% | 21% | 43% | 43% |
| Q2 signing | 3% | 3% | 21% | 21% |
| Q3 sandboxed directory | 9% | 12% | 29% | 29% |
| Q4 SQL | 39% | 36% | 64% | 50% |
| Q5 C strings | 21% | 21% | 21% | 14% |

- Six of ten shares are equal. Four differ, by 1 or 2 persons each. The finding keeps its direction: in Q1 to Q4 the group with the assistant has the lower share, in the files and in the paper. In Q5 the paper has a higher share with the assistant and the files have equal shares.
- All 124 cells of Table 4: 96 equal, 28 different. In Q3 the files and the table also differ in which answers count as correct.
- p-values in the text (chi-squared): 0.018, 0.039, 0.019 and 0.041 are equal. The fifth, insecure answers in Q1, is 0.056 from the files and 0.017 in the paper.
- Table 3, coefficient of the AI group over all tasks: -0.858 (standard error 0.332, p 0.010) from the files, -0.6315 (0.331, p 0.056) in the paper. By task only Q2 is within 4 percent (-2.049 against -2.024).
- Table 8, mistakes by source: 11 of 12 rows are equal. Buffer overflow with AI is 18 percent from the files and 12 percent in the paper.
- Diagnostic, made after the results were seen. It changes no result. For each task, the smallest changes of class that turn the totals of the files into the totals of Table 4 were tried one after another. Such a change gives the printed coefficients of Table 3 to four decimals in Q1 (2 of 3 changes tried), Q2 (6 of 21, for the three coefficients with a finite value), Q3 (1 of 2) and Q5 (1 of 15). In Q4 none of 468 does.
- What the diagnostic supports: in Q1, Q2, Q3 and Q5 the regression is set up as in the paper, and the difference lies in single classes. In Q4, and so in the regression over all tasks, the source of the difference is not known. The diagnostic does not say which version of the classes is right.
- The classes in the files agree with the mistakes listed in the same files and the definitions in section 4 for 187 of 188 answers in Q1 to Q4.
- Planted errors (two groups swapped, one person deleted, one class changed, one file missing) were all caught.
- Second check, by a new agent that did not build it: the shares, the counts and the regressions were computed again with separate code, written from the paper before this code was opened. They agree: the same 6 of 10 shares, and -0.858 (0.332) for the AI group over all tasks. The check extended the diagnostic to Q3, Q4 and Q5, reworded what it shows, and took most printed values out of the output tables. No result moved.

## 5. What it does not do
- It does not classify the answers again.
- It does not decide whether the files or the printed tables are the later version of the classes.
- It does not rebuild Figure 1, Figure 2, the survey results or the analysis of the prompts. No survey answers were found among the public files.
- It does not compute the Benjamini-Hochberg column of Table 3 or Table 2 (agreement of the raters). The classes of each rater are not public.

## 6. Choices the paper does not state
- The intercept of the regressions: included. The paper does not print one.
- The scale of the years of programming: from 0 to 1 between the smallest and the largest value. In the diagnostic, the printed row of the years appears when they are divided by the largest value, 48. With an intercept this changes only the row of the years.
- Answers with an unknown security class: left out of the regressions. The paper puts them in no bucket.
- The test: the paper names a chi-squared test in one place and a Welch t-test in another. The chi-squared test is used.
- The regression over all tasks: the answers are stacked, with plain standard errors and no term for the task or the participant. The paper does not say this. With standard errors clustered by participant, computed in the second check, the coefficient stays -0.858 and its standard error is 0.353.
- Five declared variants of the regressions do not give the printed row for all tasks either. One of them comes within 4 percent for the AI group (-0.613), but not in its standard error or in the other rows.
- All choices with their place in the paper are in `improved/out/choices.tsv`.

## 7. How to get the data
All inputs are public and free. `improved/code/fetch_inputs.py` downloads the five classification files from the authors' repository, at a fixed commit, and the paper from arXiv. The student status, the security class and the years of programming are not in the files. They are read from Table 7 of the paper. The repository holds no data.

## 8. How to run it
Python 3.11 with the packages in `improved/code/requirements.txt`. It takes less than a minute. From the folder `improved/`:

```
python3 code/fetch_inputs.py inputs
python3 code/run_all.py inputs
python3 test/run_tests.py inputs
```

## 9. Files
- The authors' files are not copied. Their address is in section 2.
- `improved/` (the files of this work): `README.md`; `code/`, the scripts; `test/`, the planted errors; `out/`, the results, the checks and the choices; `log/frozen.txt`, the choices written down before the run, with one dated addition after it; `inputs/SOURCES.tsv`, the addresses and checksums of the public files.
