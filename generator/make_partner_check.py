"""
Writes the small check file for the customer and vendor rule of Lab 2: eight transfer postings (F-21, F-42) as BKPF.csv and
BSEG.csv plus EXPECTED.csv. It is separate from INPUTS, because new vendor lines there would change the figures of Lab 1.
Every number, vendor and customer is invented.
Usage: python generator/make_partner_check.py OUTPUT_FOLDER
"""
import csv, os, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
# pair, transaction, amount, (field, first partner, second partner), flagged, reason
PAIRS = [("P1", "F-42", "4310.55", ("LIFNR", "0000100523", "0000100523"), "YES", "Same vendor on both journals"),
         ("P2", "F-42", "2875.00", ("LIFNR", "0000100523", "0000100617"), "NO", "Same accounts and amount, but another vendor"),
         ("P3", "F-21", "1964.20", ("KUNNR", "0000200041", "0000200041"), "YES", "Same customer on both journals"),
         ("P4", "F-21", "3390.00", ("KUNNR", "0000200041", "0000200077"), "NO", "Same accounts and amount, but another customer")]
H = "BUKRS BELNR GJAHR BLART BLDAT BUDAT MONAT CPUDT CPUTM USNAM TCODE XBLNR BKTXT WAERS STBLG STJAH AWKEY AWTYP STODT".split()
L = "BUKRS BELNR GJAHR BUZEI BSCHL KOART SHKZG WRBTR DMBTR DMBE2 MWSKZ HKONT LIFNR KUNNR KOSTL SGTXT XAUTO".split()
head, line, exp = [], [], []
n = 100900000
for i, (pair, tcode, amt, (field, p1, p2), flag, why) in enumerate(PAIRS):
    kind, recon = ("K", "160000") if field == "LIFNR" else ("D", "140000")
    for j, partner in enumerate((p1, p2)):
        n += 1
        no, day = f"{n:010d}", f"2025-0{i + 3}-17"
        head.append(dict(BUKRS="1000", BELNR=no, GJAHR="2025", BLART="SA", BLDAT=day, BUDAT=day, MONAT=str(i + 3), CPUDT=day,
                         CPUTM=f"1{j}:2{i}:15", USNAM=("FMUELLER", "CSCHULZ")[j], TCODE=tcode, BKTXT="Transfer posting", WAERS="EUR",
                         AWKEY=f"{no}10002025", AWTYP="BKPF"))
        for b, (side, acc, k) in enumerate((("S", recon, kind), ("H", "480000", "S")), 1):
            line.append(dict(BUKRS="1000", BELNR=no, GJAHR="2025", BUZEI=f"{b:03d}", BSCHL={"K": "21", "D": "01", "S": "50"}[k], KOART=k,
                             SHKZG=side, WRBTR=amt, DMBTR=amt, DMBE2=amt, HKONT=acc, KOSTL="100110" if k == "S" else "",
                             SGTXT="Transfer posting", **({field: partner} if k != "S" else {})))
        exp.append(dict(PAIR=pair, BUKRS="1000", BELNR=no, FLAGGED=flag, REASON=why))
for name, rows, cols in (("BKPF", head, H), ("BSEG", line, L), ("EXPECTED", exp, ["PAIR", "BUKRS", "BELNR", "FLAGGED", "REASON"])):
    with open(os.path.join(OUT, name + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, restval="")
        w.writeheader()
        w.writerows(rows)
