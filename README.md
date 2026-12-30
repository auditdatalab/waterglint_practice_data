# SAP audit analytics: Free labs on synthetic SAP data

**By [Audit Data Lab](https://auditdatalab.com).** Every test is checked against an answer key. You get the result in one click. You don't need to code. You need to know the right questions, and how to check the answers.

Each lab is one audit test, done in your browser in Google Colab, with nothing to install.

**What you'll learn**
* Work with ready SAP style tables, as if you had just downloaded them
* Run a complete audit test in one click and reproduce real exceptions
* See case by case why SAP's standard control did not stop them
* Explore the result with AI and prepare for the talk with the control owner
* Keep the test and its result as an audit trail you can rerun

The data is invented: one fictional manufacturer, WaterGlint Components Group, with 27 SAP style tables for fiscal year 2025 and ten planted findings hidden among harmless look alikes. Version 1.3 adds honest invoices that look like duplicates on every field a test compares, as in real data: the test flags them, and you clear them in the review. Until version 1.3 this company was called Lakeside Components Group; version 1.4 changes only the name, and every figure is the same. Version 1.5 adds manual journals that were posted twice.

## The labs

| Lab | The audit question | Run it in your browser |
|---|---|---|
| [Lab 1: Duplicate vendor invoices SAP did not catch](labs/01_duplicate_invoices/) | Which supplier invoices were paid twice, and why did SAP's own check not stop them? | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/waterglint_practice_data/blob/main/labs/01_duplicate_invoices/notebook.ipynb) |
| [Lab 2: Manual journals booked twice](labs/02_duplicate_journals/) | Did anyone book the same manual journal twice? | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/waterglint_practice_data/blob/main/labs/02_duplicate_journals/notebook.ipynb) |

Click the button, sign in with any Google account, and follow the notebook from top to bottom. The observation, ready to adapt, and the answers to expect from management are on the pages **[auditdatalab.com/lab1](https://auditdatalab.com/lab1)** and **[auditdatalab.com/lab2](https://auditdatalab.com/lab2)**.

> Practice data only. Never paste your company's data into a public AI tool; follow your organisation's AI policy.

## Teachers, students and people who code

The dataset is free to use in classes and training. You can also open the tables in Excel or an audit tool, run the reference solutions in Python on your own computer, or rebuild the data from its fixed seed: see **[USING_THE_DATA.md](USING_THE_DATA.md)**. Table and field descriptions are in **[DATA_DICTIONARY.md](DATA_DICTIONARY.md)**, expected results in **[ANSWER_KEY](ANSWER_KEY/)**.

## Licence

Data and documentation: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT (see LICENSE). Please credit "WaterGlint practice data by Audit Data Lab" when you use it in training material.

*Educational material, not professional advice for any specific organisation.*
