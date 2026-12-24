# Provenance log

**Dataset:** WaterGlint practice data by Audit Data Lab, version 1.4
**Built:** 23 December 2026 (first release 7 December 2026)

## Sources used

* SAP's publicly documented table and field names (T000, T001, T001A, TCURR, LFA1, LFB1, LFBK, TIBAN, EKKO, EKPO, EKBE, BKPF, BSEG, BSIK, BSAK, REGUH, REGUP, PA0001, PA0002, PA0009, ANLA, CDHDR, CDPOS, SKA1, SKAT) and standard behaviour described in public documentation (document types, posting keys, clearing, reversal link, duplicate invoice check flag).
* General, textbook audit analytics test ideas (duplicate payments, period cut off, threshold clustering, three way match, segregation of duties, vendor and employee bank match, vendor bank changes), which are widely published.

## Sources NOT used

* No data, file, script, template, configuration or document from any employer, client or real SAP system.
* No real company, supplier, employee or bank account. Names are built at random from invented word lists; IBANs are random numbers with a valid check digit; tax numbers are random.

## How it was made

* Written from scratch in Python (generator/generate.py, generator/make_raw.py), using only the standard library.
* All values come from a pseudo random generator with the fixed seed 20250101, so anyone can rebuild an identical copy.
* The planted findings and their target counts were designed first (see ANSWER_KEY), then the generator was tuned until the reference tests returned exactly those counts.

## Change log

* v1, 7 December 2026: first release. Nine planted findings with look alikes, Lab 1 figures reproduced exactly.
* v1.1, 8 December 2026, after practitioner review: replaced "round amount invoices without PO" (a normal business case) with "invoice paid, goods not received", and "night and weekend journals" (normal in round the clock businesses) with "bank account switched around a payment run". Added goods receipts (WE documents) and purchase order history (EKBE); invoices against purchase orders now post item by item to GR/IR. Bank changes now appear as deleted and inserted LFBK records, with IBANs in TIBAN. Payments now come from payment runs with run data (REGUH, REGUP), payment methods, house banks and cash discount. Added a Google Colab notebook. Lab 1 figures unchanged.
* v1.2, 10 December 2026: accounting, payment run and answer key files rebuilt. Lab 1 figures unchanged.
* v1.3, 21 December 2026: look alikes a reviewer clears. Added 40 honest invoice cases that look like duplicates on every field a test compares (instalments, milestones, customer number as reference, empty reference, reissued invoices, swapped digits, repeat deliveries, the same service at two sites) and labelled 4 more that arose by chance, all with VERDICT LOOK_ALIKE and the reason in the answer key. They draw from their own random stream, so the 32 duplicate cases, EUR 197,100.90 and all other findings are unchanged; document numbers after the first new invoice moved up (entry order). Realism fixes: NAME1 now at most 35 characters (legal form in the new field NAME2), BKTXT at most 25 characters (three texts shortened), SGTXT at most 50 characters. Group currency: DMBE2 on BSEG, BSIK and BSAK (EUR, monthly rate), and the small tables T000 (client currency), T001A (DMBE2 is group currency) and TCURR (exchange rates), so a test can report every amount in one currency.
* v1.4, 23 December 2026: new company name. The invented company was called Lakeside Components Group until version 1.3; from version 1.4 it is WaterGlint Components Group. Only the company name (T001) and the code of the chart of accounts (T001, SKA1, SKAT: WGCA, before LCCA) changed. All other tables, the answer key and every figure are identical to version 1.3.
* 24 December 2026: the Lab 1 test now uses the same rules as the Lab 1 Runner, so both give the same cases and amounts (50 cases, 32 of them real). ANSWER_KEY/README.md has the new counts. The data, answer_key.csv and the 32 duplicate cases are unchanged.
