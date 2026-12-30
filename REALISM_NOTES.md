# Simplifications and assumptions

The aim is "realistic enough that an auditor recognises it", not a perfect copy of an SAP system. These are the conscious simplifications. Version 1.1 removed several of them after review by an SAP audit practitioner (see the change log in PROVENANCE.md).

1. **BSEG has 28 fields** instead of several hundred. BSIK and BSAK are derived from it.
2. **One currency per company code.** Every document is in the company code currency, so WRBTR equals DMBTR.
3. **Goods receipts are included as accounting documents (WE) and in EKBE,** but there are no MKPF/MSEG material document tables and no stock balances. Receipts from December 2024 appear in EKBE only.
4. **MIRO invoices** use the same number for the invoice document and the accounting document. In a real system the RBKP invoice number and the FI document number usually differ and are linked through AWKEY.
5. **Down payment clearing is simplified:** one clearing document (type AB) clears the down payment and the final invoice, instead of the full transfer posting.
6. **Bank changes** are logged as one deleted and one inserted LFBK record, as XK02 does; TIBAN keeps the IBANs of old accounts. Real systems can also hold several accounts per vendor (partner bank types) and IBAN changes logged under their own change object; here every vendor has one account at a time.
7. **Payment runs** have one run per company code and run date, no proposal records, and no payment medium or bank statement. The outgoing payments clearing account 113109 is therefore never cleared by a bank statement posting.
8. **Cash discount** is posted to one account without the tax correction a real system makes.
9. **Number ranges** follow common defaults (SA 01, AB 015, AF 02, WE 49, KZ 15, KG 17, KR 19, ZP 20, RE 51). Numbers are assigned in entry order per company code and document type.
10. **No public holidays,** except for the duplicate journals added in version 1.5. Working days are Monday to Friday. Times are server time, one time zone for all three company codes.
11. **Payments made in January 2026** are not in the extract. Their numbers still appear in AUGBL of the December invoices they cleared.
12. **Dormant vendors** are defined within 2025 (no postings until autumn), because the extract covers one year only.
13. **Look alikes are fewer than in real data.** Version 1.3 adds 44 cases of honest invoices that a duplicate test is right to flag and a reviewer clears (see ANSWER_KEY). Real systems usually give many more for every real duplicate; here they are kept small enough to review by hand.
14. **XAUTO is simplified.** It is set on tax, cash discount, goods receipt and invoice receipt clearing, bank clearing of payments, goods receipts and depreciation. Which lines carry it in a real system depends on the transaction and the settings.
15. **Duplicate journals are more frequent than in real data.** 26 real cases among 4,547 tested journals are enough to practise on; a real system may have none or a few.
16. **Journal transactions are a small selection.** Most manual journals are FB50; the other shares (F-02, FB01, FBV0, FBR2, FBS1, F-04, uploads, and the company's own ZFI_ACCRUAL and ZFI_ALLOC) are invented.
17. **Journals are small.** Many have several debits and several credits, but the largest has 35 lines. Real collective journals can have hundreds. How often each type occurs is invented.
18. **No customer postings.** KUNNR is always empty. Eight extra journals in labs/02_duplicate_journals/partner_check show the customer and vendor rule.
19. **FAGLFLEXT is added up from BSEG.** SAP writes these totals when it posts. Here they are made from the finished lines, with one ledger (0L) and without segments, profit centres, negative postings or document splitting. Opening balances (period 0) are not included.
