# Answer key: what is hidden in the practice dataset

Try the tests first. The full list of planted cases, by document number, is in answer_key.csv in this folder. Each row has TEST, CASE, VERDICT (REAL for a true finding; NOISE for a legitimate look alike that a good test clears on the data alone; LOOK_ALIKE for an honest invoice or journal that a good test is right to flag and a reviewer clears with the documents; OTHER_DATE for journals repeated on another posting date, which the Lab 2 rule only counts), ROLE, BUKRS, BELNR, LIFNR, PERNR, XBLNR, AMOUNT and a plain English DETAIL.

The dataset is rebuilt from a fixed random seed, so these numbers are the same on every machine. The script generator/check_all.py reproduces every count below.

## Expected results per test

| Test | What is planted (REAL) | Look alikes (NOISE) | A simple test returns |
|---|---|---|---|
| A01 Duplicate vendor invoices | 34 duplicate pairs, of which 26 paid twice (EUR 197,100.90 paid more than once); 3 of the 34 are a recurring charge posted twice in one month | 20 reversals, 9 recurring charges at a fixed amount (5 quote the same contract number every month, 4 a generic word or nothing), 15 down payments, 80 full credit memos quoting the invoice reference (40 of them MIRO credit memos, which enter the naive test) | 462 pairs on an exact match (440 before version 1.3); plus 44 LOOK_ALIKE cases a good test may flag, see "Version 1.3" below |
| A02 Journals entered after period close | 60 manual journals (SA) entered after the close date of their period | 40 year end adjustments in period 13, entered before its close | 60 when the close date is looked up by period (MONAT); 79 when it is looked up by the month of the posting date, because 19 period 13 adjustments then look late |
| A03 Invoices just under the approval limit | 46 invoices without PO from one consulting vendor between EUR 4,800 and 4,999.99 | 44 other invoices in that range, spread over many vendors | 90 lines; the cluster appears when you group by vendor |
| A04 Invoice paid, goods not received | 25 paid MIRO invoices: 15 with no goods receipt at all, 10 where part of the quantity never arrived | Service items without goods receipt by design (EKPO WEPOS empty); 325 invoices whose goods receipt was posted a few days after the invoice but before payment | 950 invoices if service items are not excluded, 25 when only goods items (WEPOS X) are compared |
| A05 Vendor bank account equals employee bank account | 4 vendors | 6 employee vendors (account group ZEMP) | 10 matches |
| A06 Bank account switched around a payment run | 3 payments: the vendor's account was replaced the evening before a payment run and restored the next morning | 25 permanent bank changes | 382 payments from 27 vendors went to an account that is not in LFBK today; 3 when you look for an account used only once between payments to the usual account (REGUH alone), or for an account inserted and deleted within 14 days (CDPOS) |
| A07 Invoice dated before the purchase order | 35 invoices | none | 35 |
| A08 Dormant vendor reactivated with a bank change | 3 vendors: no postings until autumn 2025, bank change, then a large invoice paid within days by manual payment | 3 seasonal vendors without a bank change; 25 bank changes on active vendors | 3 vendors with a first posting from September and a bank change |
| A09 Vendor created and invoiced by the same user | 20 invoices, 3 vendors created in 2025 by AP clerk TNOWAK | none | 20 |
| A10 Duplicate manual journals | 26 journals posted twice with the same posting date (EUR 248,203.80 booked more than once) | 53 harmless repeats: 15 reversed and entered again, 10 with another cost centre, 10 with the amounts swapped between two lines, 12 monthly series, 3 made completely by SAP, 3 payroll postings; plus 10 LOOK_ALIKE and 4 OTHER_DATE cases | 36 cases when complete lines are compared: 26 real and 10 look alikes |

## Version 1.3: Look alikes a reviewer clears

Real data is full of honest invoices that look like duplicates on every field a test can compare. Up to version 1.2 almost every pair the Lab 1 test flagged was a planted duplicate, which no real system gives. Version 1.3 adds 40 such cases, built from common, publicly described causes of false positives in duplicate payment testing, and labels 4 more that arose by chance. Their counts are invented and kept small enough to review by hand; real data usually gives far more. The 32 real cases, their documents and EUR 197,100.90 are unchanged. Every other finding (A02 to A09) is unchanged. Document numbers of invoices and payments entered after the first new invoice moved up, because SAP numbers documents in entry order.

| Kind (VERDICT LOOK_ALIKE) | Cases | What it is | How a reviewer clears it | Lab 1 test |
|---|---|---|---|---|
| Instalments | 4 | One invoice billed in 2 to 4 equal instalments, each posted with the invoice reference | Texts say instalment 1 to N of N; together they equal the invoice | Flagged |
| Milestones | 4 | Fixed price project billed 50/50, both quoting the contract number | Texts name different milestones | Flagged |
| Customer number as reference | 3 | Supplier prints our customer number on every bill; two one off charges at the same price | Two orders, two deliveries | Matched, but below EUR 500 |
| Empty reference | 4 | Two small charges at the same tariff entered without a reference | Different shipment numbers in the texts | Matched, but below EUR 500 |
| Reissued invoice | 4 | Invoice cancelled by a full credit note and reissued with a suffix; only the reissue was paid | Credit note text names both numbers | Flagged |
| Swapped digits by chance | 7 | Same amount, running numbers that differ by two swapped characters (3 planted, 4 by chance) | Different periods or deliveries; numbers fit the supplier's sequence | 6 flagged, 1 below EUR 500 |
| Repeat delivery | 12 | Two deliveries of one item on one day, consecutive invoice numbers | Two delivery notes | Not flagged |
| Same service at two sites | 6 | Same service at two sites on one day, unrelated numbers, same text | Different cost centres, each site confirms | Not flagged |

The Lab 1 test (labs/01_duplicate_invoices/solution.py) flags 50 cases: the 32 real duplicates and 18 look alikes (4 instalments, 4 milestones, 4 reissued invoices, 6 with swapped digits). It counts pairs below EUR 500, but leaves them out. The last two kinds have different references on the same day; the test does not pair them, because on real data that rule finds far too many honest invoices.

## Version 1.5: Duplicate manual journals

The rule: two manual journals with different numbers, the same company code, currency and posting date, and the same complete set of lines (account, debit or credit, amount, cost centre, vendor or customer). A journal is manual when at least one line was not added by SAP (XAUTO) and its transaction lets the user type the fields, or the transaction is blank and AWTYP is BKPF or BKPFF.

| Step | Result |
|---|---|
| Documents with a manual transaction or an uploaded journal | 4,568 |
| Left out, because SAP added every line | 6 |
| Left out, because the journal was reversed (accruals entered with FBS1 stay in) | 15 |
| Manual journals tested | 4,547 |
| **Cases with the same posting date** | **36**: 26 real, 10 look alikes |
| More cases in the same period with another posting date (only counted) | 4 |

| Real cases | Number |
|---|---|
| Two users, same entry | 5 |
| Same user, entered again minutes later | 4 |
| Lines typed in another order | 3 |
| Several debits and several credits | 3 |
| Journal with an automatic tax line | 2 |
| Parked journal posted, and typed again | 2 |
| Copied with post with reference | 2 |
| Upload without a transaction code | 2 |
| Accrual in FBS1 and again in FB50 | 1 |
| Already corrected by hand | 2 |

Booked more than once: EUR 151,490.40, PLN 259,807.80 and GBP 30,099.98, together EUR 248,203.80 in the group currency. Two cases (EUR 12,123.57) were already corrected with an opposite journal.

Many journals have several debits and several credits: 11 of the 26 real cases, 2 look alikes and 16 harmless repeats among them. In 8 of the repeats only the credit side differs, by one cost centre or by two swapped amounts, so a test that compares only the debit side fails there.

What happens when one rule is missing: 39 cases if XAUTO is ignored, 39 if AWTYP is ignored, 46 if reversed journals stay in, 50 if the cost centre is not compared. 35 if reversed FBS1 accruals are dropped, 34 if blank transaction codes are dropped, 34 if one automatic line takes a journal out, and 33 if the lines are compared in the order they were typed.

## Lab 1 in detail: Duplicate vendor invoices SAP did not catch

Results of the Lab 1 test (labs/01_duplicate_invoices/solution.py):

| Step | Result |
|---|---|
| Vendor invoice lines (document types KR and RE) | 25,223 (version 1.2: 25,104) |
| Naive test: exact match on company code, vendor, amount and reference | **462 pairs** (version 1.2: 440) |
| After removing reversals (STBLG filled) | 25,183 lines |
| After removing credit notes (SHKZG S) | 25,143 lines |
| Empty references after cleaning | 280 lines |
| Recurring charges (same supplier, amount and reference in 3 or more months) | **9 charges with 71 invoices**: 6 cleared with one invoice per month, 3 with a month posted twice (3 pairs) |
| Other lines: after cleaning references, grouping vendors by tax number or bank account, 90 day window | 53 pairs with the same reference (31 real, 22 look alike) |
| Near references: one reference in the other, or two characters swapped | 4 and 7 pairs, all look alike |
| Pairs below EUR 500, counted and left out | 8 pairs, all look alike |
| Duplicate pairs reported (53 plus 11 plus 3 recurring exceptions less 8) | **59 pairs in 50 cases**: 34 pairs in the 32 real cases, 25 pairs in 18 look alike cases |
| Both invoices cleared by a payment (ZP or KZ) | **47 pairs**, of which 26 in real cases |
| Money paid more than once | flagged: EUR 251,508.31 and PLN 86,275.27 in 38 cases, together EUR 271,713.30 in the group currency; real after review: **EUR 197,100.90** in 24 cases |
| Real paid pairs that the naive test missed completely | **9** |
| Pairs cleared on both sides but not paid twice (the "cleared is not paid" trap) | 7, of which 3 in real cases |
| Active vendor records without the duplicate check flag (LFB1 REPRF empty) | **268 of 704 = 38.1%** |
| Real paid pairs involving a vendor without the flag | **20 of 26** |
| Cases paid more than once involving a vendor without the flag (the Lab 1 check) | **18 of 24** |

Reconciliation of the 462 naive pairs, so that every pair has a reason:

| Reason | Pairs |
|---|---|
| Reversed or reversal document | 60 |
| Credit note | 40 |
| Recurring charge, one invoice per month (cleared) | 319 |
| Recurring charge posted twice in one month (exception) | 3 |
| Invoice dates more than 90 days apart | 0 |
| Duplicate invoice (18 real, 22 look alike; 7 of the look alikes are below EUR 500) | 40 |
| **Naive total** | **462** |
| Plus duplicate pairs the naive test missed (reference typed differently, or a second vendor account) | 13 |
| Plus near references the naive test can't see (all look alike) | 11 |
| Less pairs below EUR 500 | 8 |
| **Duplicate pairs reported (3 plus 40 plus 13 plus 11 less 8)** | **59** |

How the 26 paid pairs break down:

* **15 pairs with the identical reference on the same vendor account** (the naive test finds them): 4 posted once against the purchase order (MIRO) and once as a direct invoice (FB60), 6 entered twice with identical data, 2 supplier reminders posted as new invoices with a new invoice date, and one invoice posted three times (3 pairs).
* **5 pairs with the reference typed differently**: a space, leading zeros, the letter O for a zero, slash versus dash, lower case.
* **4 pairs with the same supplier under two vendor accounts**: 2 linked by tax number, 2 by the same bank account.
* **2 recurring charges posted twice in one month**: a leasing instalment (reference LV 2023 0817, EUR 6,500.00, October) and a quarterly service fee (reference SV 88231, EUR 4,200.90, July). Each instalment was entered once from the emailed PDF and once from the paper copy, dated the day it arrived. The leasing vendor has no duplicate check flag; the service fee vendor has one, but SAP's check compares the invoice date, which differed. Both postings were paid in the same payment run.
* In **3 of the 24 paid cases** the supplier later sent a credit note refunding the duplicate (EUR 29,111.57 in total); in the other 21 nobody noticed.

The 8 duplicate pairs that were not paid twice: 3 were cleared against a supplier credit note (clearing document type AB, so "cleared" but not paid), 3 carry payment block A (one of them the August rent under contract 77120, posted twice), and 2 were still open and not yet due on the extraction date.

**Reader challenge (one invoice paid three times):** case A01_01, vendor 0000100523, reference INV99355, EUR 7,323.79, documents 1900001356, 1900002010 and 1900002211 in company code 1000. It counts as 3 pairs and EUR 14,647.58 of the money paid more than once.

## Typical mistakes to look for when an AI writes the duplicate test

* Treats LIFNR or BELNR as numbers and loses the leading zeros, so joins fail.
* Skips the recurring charge rule: every monthly instalment under the same contract number then pairs with the next one, and the script reports 168 pairs instead of 59, 151 of them "paid twice" instead of 47.
* Links vendors by tax number but forgets the shared bank account, and finds only 45 of the 47 paid pairs, and misses two real ones.
* Looks for an IBAN in LFBK. LFBK has no IBAN; compare BANKS, BANKL and BANKN, or join TIBAN.
* Counts "cleared" as "paid" and reports 54 paid pairs instead of 47.
* Forgets to restrict the test to invoice document types and pairs a down payment (KZ) with its final invoice.
* Compares posting dates instead of invoice dates (BLDAT), which changes the 90 day window.
