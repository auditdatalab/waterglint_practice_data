"""Writes FAGLFLEXT.csv, SAP's totals table of the general ledger, for practice data that has BKPF and BSEG: one row per year, side,
ledger, company code and account, with the total of each period in company code currency (HSL01 to HSL16).
Usage: python make_ledger_totals.py FOLDER   (the folder with BKPF.csv and BSEG.csv; FAGLFLEXT.csv is written next to them)

Credits have a minus, as in SAP. With ACDOCA.csv in the folder the lines of the leading ledger 0L are taken from there.

SAP writes these totals when it posts. Here they are added up from all lines of the ledger, once, when the practice data is made."""
import os
import sys

import pandas as pd

HEAD = ["RYEAR", "DRCRK", "RPMAX", "RLDNR", "RRCTY", "RVERS", "RBUKRS", "RACCT"] + [f"HSL{i:02d}" for i in range(1, 17)]


def main(folder):
    b = pd.read_csv(os.path.join(folder, "BKPF.csv"), dtype=str, keep_default_na=False)
    s = pd.read_csv(os.path.join(folder, "BSEG.csv"), dtype=str, keep_default_na=False)
    if "BSTAT" in b:
        b = b[~b.BSTAT.isin(["V", "W", "Z", "D", "M", "S"])]
    key = ["BUKRS", "BELNR", "GJAHR"]
    x = s.merge(b[key + ["MONAT"]], on=key)
    x["CENT"] = x.DMBTR.map(lambda v: round(float(v) * 100)) if "DMBTR" in x else 0
    if "XNEGP" in x:  # a negative posting lowers the other side
        neg = x.XNEGP == "X"
        x.loc[neg, "SHKZG"], x.loc[neg, "CENT"] = x.loc[neg, "SHKZG"].map({"S": "H", "H": "S"}), -x.loc[neg, "CENT"]
    if "SHKZG" in x:
        x.loc[x.SHKZG == "H", "CENT"] *= -1
    if os.path.isfile(os.path.join(folder, "ACDOCA.csv")):
        a = pd.read_csv(os.path.join(folder, "ACDOCA.csv"), dtype=str, keep_default_na=False).query("RLDNR == '0L'")
        x = a.rename(columns=dict(RBUKRS="BUKRS", DRCRK="SHKZG", RACCT="HKONT")).merge(b[key + ["MONAT"]], on=key)
        x["CENT"] = x.HSL.map(lambda v: round(float(v) * 100))
    x["P"] = "HSL" + x.MONAT.astype(int).map("{:02d}".format)
    t = x.pivot_table(index=["GJAHR", "SHKZG", "BUKRS", "HKONT"], columns="P", values="CENT", aggfunc="sum", fill_value=0).reset_index()
    t = t.rename(columns=dict(GJAHR="RYEAR", SHKZG="DRCRK", BUKRS="RBUKRS", HKONT="RACCT")).assign(RPMAX="016", RLDNR="0L", RRCTY="0", RVERS="001")
    for c in HEAD[8:]:
        t[c] = (t[c] if c in t else pd.Series(0, index=t.index)).map(lambda v: f"{int(v) / 100:.2f}")
    t.sort_values(["RBUKRS", "RYEAR", "RACCT", "DRCRK"], ascending=[True, True, True, False])[HEAD].to_csv(os.path.join(folder, "FAGLFLEXT.csv"), index=False, lineterminator="\n")
    print(f"{folder}: {len(t)} rows, {t.RACCT.nunique()} accounts")


if __name__ == "__main__":
    main(sys.argv[1])
