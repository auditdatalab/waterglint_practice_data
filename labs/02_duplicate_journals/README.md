# Lab 2: Duplicate manual journal entries

**The question:** Did anyone book the same manual journal twice?

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/waterglint_practice_data/blob/main/labs/02_duplicate_journals/notebook.ipynb)

Click the button to run this lab in your browser. Nothing to install, and you do not need to code. The risk, the observation and the answers to management are on the page **[auditdatalab.com/lab2](https://auditdatalab.com/lab2)**.

## How the lab works

| Step | What you do |
|---|---|
| 1. Get the data | One click loads the WaterGlint practice tables |
| 2. Run the test | One click picks the manual journals, compares them, shows every case, and saves an Excel file |
| 3. Read the result from the generated Excel file | Summary, Details and Run log |
| 4. Ask AI about your result | Starter questions for Gemini, then your own. Exploratory: always validate an AI answer before you draw a conclusion |
| 5. Exercise: Is anything missing? | Compare one account with SAP's own totals and find the transaction the test does not know. In Excel, with a box that checks your answers. Free to use in class |

## What the test does

1. Take the manual journals of the period: documents entered with one of 27 transactions such as FB50 and FB01, and documents without a transaction that come from accounting (field AWTYP is BKPF or BKPFF). Uploads and robots can arrive this way.
2. Leave out a document only when SAP created every line of it (field XAUTO).
3. Leave out reversed journals. An accrual entered with a reversal date (FBS1) stays in.
4. Two journals are a case when company code, currency, posting date and the complete set of lines are the same: account, debit or credit, amount, cost centre, vendor and customer. The order of the lines does not matter.

## What the test finds

| Finding | Flagged by the test | Real duplicates after review (answer key) |
|---|---|---|
| Accounting documents of the year | 56,208 | |
| Manual journals tested | 4,547, with 18,407 lines | |
| Potential duplicate cases | 36, with 72 journals | 26, with 52 journals |
| Booked more than once | EUR 290,158.93 | EUR 248,203.80 |
| Of this already corrected by hand | 2 cases, EUR 12,123.57 | 2 cases, EUR 12,123.57 |
| Still to reverse | | 24 cases, EUR 236,080.23 |
| Entered by two different users | 12 cases | 12 cases |

The other 10 cases are look alikes: two months posted on one day, a fee in two equal parts, the same repair on two machines, the same training for two groups. The column ANSWER KEY in the result file says how a reviewer clears each one. On your own data that is the review you do with accounting. Every case is a potential duplicate until it is confirmed.

## Transactions the test does not know

Companies build their own transactions, and no list from outside can know them. So the test names every transaction that is on neither of its two lists and does not test it. On the practice data these are ZFI_ACCRUAL (134 documents, 2 users) and ZFI_ALLOC (96 documents, 1 user, BATCH_FI).

The number of users is a hint:

* Several users: people start it, so it is probably manual.
* One technical user, or very many documents: it is probably a program.

It is only a hint. Two questions decide: Does a person start it, and can that person change amounts, accounts or cost centres? If yes, add the transaction to the list MANUAL at the top of solution.py and run the test again. If no, add it to NOT_TESTED. More on this in the guide [Manual journal entries in SAP](https://auditdatalab.com/manual-journal-entries-in-sap).

## Files in this folder

| File | Content |
|---|---|
| README.md | This page |
| notebook.ipynb | The Colab notebook for this lab |
| solution.py | The test, with its two lists of transactions at the top |
| lab2_duplicate_journals.xlsx | The result of the test, as Step 2 generates it |
| partner_check | A small check that journals with another vendor or customer are not taken for duplicates |
| step3_sheets.png, download_button.png | Images used in the notebook |
| t_account.png | The picture of this lab, used in the email |

## On your own SAP

| Table | Fields used |
|---|---|
| BKPF (document headers) | BUKRS, BELNR, GJAHR, BLART, BUDAT, MONAT, CPUDT, CPUTM, USNAM, TCODE, XBLNR, BKTXT, WAERS, STBLG, STJAH, STODT, AWTYP |
| BSEG (document lines) | BUKRS, BELNR, GJAHR, BUZEI, SHKZG, HKONT, WRBTR, DMBE2, KOSTL, LIFNR, KUNNR, SGTXT, XAUTO |
| SKAT (names of the accounts) | SPRAS, SAKNR, TXT50 |
| T000 (group currency) | MWAER |
| FAGLFLEXT (SAP's totals, for the exercise in Step 5) | RYEAR, DRCRK, RBUKRS, RACCT, HSL01 to HSL16 |

You need read only access to these tables. [Which SAP auditor access to request](https://auditdatalab.com/sap-access-for-auditors) shows exactly what to ask your IT team for, display only.

**solution.py is the learning version.** It is built and checked only on the WaterGlint files, and on any other files it marks the result "NOT VALIDATED" or stops. For your own SAP data there is the **[Lab 2 Runner](https://auditdatalab.com/lab2-runner)**: it reads real exports, checks them, names the risk of each case and fills an audit working paper. The cases, their numbers and the amounts are the same on the practice data. During early access it is free for all postings up to 30 June 2027.

## Challenge

Four more journals were booked twice, but with another posting date in the same period. The test counts them and does not list them. Can you find them? Try first, then check the answer key.

Practice data only. Never paste your company's data into a public AI tool.
