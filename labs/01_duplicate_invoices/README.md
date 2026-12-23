# Lab 1: Duplicate vendor invoices SAP did not catch

**The question:** which supplier invoices were paid twice, and why did SAP's own duplicate check not stop them?

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/waterglint_practice_data/blob/main/labs/01_duplicate_invoices/notebook.ipynb)

Click the button to run this lab in your browser. Nothing to install, and you do not need to code.

## How the lab works

| Step | What you do |
|---|---|
| 1. Get the data | One click loads the WaterGlint practice tables |
| 2. Run the test | One click shows every case the test flags and why SAP's own check did not stop it, separates the real duplicates from the look alikes, and saves an Excel file |
| 3. Read the result from the generated Excel file | Download it with one click: Summary, Details and Run log sheets, and the gap in SAP's standard check |
| 4. Ask AI about your result | Three starter questions for Gemini about the result, then your own. Exploratory: always validate an AI answer before you draw a conclusion |

## What the test finds

SAP's own duplicate check compares company code, vendor, currency, invoice date and reference, typed exactly the same, and only for vendors where the check is switched on (LFB1 REPRF). The test finds what slips through.

| Finding | Flagged by the test | Real duplicates after review (answer key) |
|---|---|---|
| Look alike pairs a simple match on vendor, amount and reference gives you | 462 | |
| Potential duplicate cases (groups of matching invoices) | 47, with 98 invoices | 32, with 65 invoices |
| Cases paid more than once | 39: EUR 242,322.14 and PLN 85,258.55 | 24, EUR 197,100.90 paid too much |
| Of the money paid more than once, already credited by the suppliers | 3 cases, EUR 29,111.57 | 3 cases, EUR 29,111.57; still to recover EUR 167,989.33 |
| Cases posted twice, not paid twice | 8 | 8: 2 still open and not blocked, 3 on payment block, 3 already corrected with a supplier credit note |
| Cases SAP would have caught, but its check is switched off for the vendor | 7, EUR 61,510.99 | 7, EUR 61,510.99 |
| Exact copies at vendors with the check on: SAP warned, the warning was confirmed | 3 | none |
| Cases that slip through SAP's check even when it is switched on | 37 | 25, EUR 135,589.91 |
| Of these, the invoice date differs | 37 | 25 |
| Of these, the reference is typed differently | 8 | 8 |
| Of these, the same supplier has two vendor accounts | 6 | 6 |

The test flags 15 cases that are not duplicates: instalments, milestones, a customer number printed as the reference, small charges without a reference. Real data is full of these. On WaterGlint the column ANSWER KEY in the result file says which cases are real and why the others can be cleared; on your own data that is the review you do with accounts payable.

A case can have more than one reason. Every case is a potential duplicate until it is confirmed with the control owner.

## The result file

The test saves lab1_duplicate_invoices.xlsx with three sheets. **Summary** has one row per case: the cases paid more than once first, largest amount first, then the cases posted twice but not paid twice, with what to do about each. It shows whether SAP's duplicate check is on for the vendor and why SAP did not stop the case, in one sentence. **Details** shows the invoices of each case directly below each other; its first columns are exactly the fields SAP's check compares, so you see at a glance what differs, and the column THIS INVOICE says whether each invoice was paid, is on payment block, is still open or was cleared with a credit note. **Run log** records what ran and on which data: the script and input file fingerprints (SHA256), the rows read, the count after each step and the result, so the run can be evidenced and repeated.

## Files in this folder

| File | Content |
|---|---|
| README.md | This page |
| notebook.ipynb | The Colab notebook for this lab |
| solution.py | The test, with its settings (date window, recurring months) at the top |
| lab1_duplicate_invoices.xlsx | The result of the test, as Step 2 generates it (for the download button in Step 3) |
| step3_sheets.png, download_button.png | Images used in the notebook |
| four_ways.png | How many of the 32 known cases SAP's check, a simple match and the Audit Data Lab test find (used on the web page and in the email) |

## On your own SAP

To run the same test at work, extract these tables from SAP (for example with SE16N, filtered on your company codes and fiscal year) and save them as text files:

| Table | Fields used |
|---|---|
| BKPF | BUKRS, BELNR, GJAHR, BLART, BLDAT, CPUDT, USNAM, XBLNR, WAERS, STBLG |
| BSEG | BUKRS, BELNR, GJAHR, KOART, LIFNR, SHKZG, WRBTR, AUGBL |
| LFA1 | LIFNR, NAME1, STCD1, SPERR, LOEVM |
| LFB1 | LIFNR, BUKRS, REPRF, SPERR |
| LFBK | LIFNR, BANKS, BANKL, BANKN |

You need read only access to these tables. [Which SAP auditor access to request](https://auditdatalab.com/sap-access-for-auditors) shows exactly what to ask your IT team for, display only.

**Expect more work on real data.** WaterGlint is small: about 55,000 documents with 165,000 lines. A real company can have millions of lines in BKPF and BSEG, and in BSIK and BSAK too. Getting the data out and cleaning it usually takes most of the time of a test (surveys of data analysts put it at roughly half to 80%), and the script can run for minutes or hours instead of seconds. For very large tables, extract by company code or by period.

**solution.py is the learning version.** It is built and checked only on the WaterGlint files. It does not check your files, your settings or completeness, so on any other files it runs but marks the result "NOT VALIDATED" (at the top of the output and on a first sheet in the Excel file). A work kit for your own SAP data is in preparation.

Run the test where your organisation allows company data. Never paste company data into a public AI tool.

## Challenge

In the practice dataset, one invoice was paid three times, not twice. Can you find it? Try first, then check the answer key (case A01_01).

Practice data only. Never paste your company's data into a public AI tool.
