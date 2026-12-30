"""
Lab 1 test: duplicate vendor invoices SAP did not catch.

The learning version, for the WaterGlint practice data. It reads seven SAP tables, finds the potential
duplicates and saves them in lab1_duplicate_invoices.xlsx (sheets Summary, Details and Run log).
On the practice data the cases, their numbers and the amounts are the same as in the Lab 1 Runner: 50 cases, 32 of them real.
Run:  python solution.py FOLDER_WITH_THE_CSV_FILES
"""
import hashlib, os, platform, re, sys
from datetime import datetime
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

# Settings you can change
WINDOW_DAYS = 90        # invoice dates at most this many days apart
RECURRING_MONTHS = 3    # the same charge in this many months is a recurring charge (rent, lease, service)
MIN_AMOUNT = 500        # smaller pairs are counted, but left out (in the group currency)
MIN_LENGTH = 5          # shorter references are too short to call them near

INVOICES, PAYMENTS, CREDIT_NOTES = ["KR", "RE"], ["KZ", "ZP"], ["KG"]   # document types (BKPF BLART)
OUT = "lab1_duplicate_invoices.xlsx"
STARTED = datetime.now()
STEPS = []


def step(label, count, unit):
    STEPS.append((label, count, unit))
    print(f"  {label}: {count if isinstance(count, str) else format(count, ',')} {unit}".rstrip())


# ------------------------------------------------------------------ read the tables
IN = sys.argv[1] if len(sys.argv) > 1 else next((f for f in ("waterglint_practice_data/INPUTS", "INPUTS") if os.path.isdir(f)), "INPUTS")
LINE_FIELDS = "BUKRS BELNR GJAHR LIFNR BLART BLDAT CPUDT XBLNR WAERS SHKZG WRBTR DMBE2 SGTXT ZLSPR AUGBL AUGDT"
FIELDS = {"BSIK": LINE_FIELDS, "BSAK": LINE_FIELDS, "BKPF": "BUKRS BELNR GJAHR BLART USNAM STBLG",
          "LFA1": "LIFNR NAME1 STCD1 ERDAT SPERR LOEVM", "LFB1": "LIFNR BUKRS REPRF SPERR",
          "LFBK": "LIFNR BANKS BANKL BANKN", "T000": "MWAER"}
TABLES = list(FIELDS)
path = lambda name: os.path.join(IN, name + ".csv")


def read(name):
    if not os.path.exists(path(name)):
        sys.exit(f"Stopped: {path(name)} is missing.")
    table = pd.read_csv(path(name), dtype=str, keep_default_na=False)
    missing = [f for f in FIELDS[name].split() if f not in table.columns]
    if missing:
        sys.exit(f"Stopped: {name}.csv has no column {', '.join(missing)}. This learning version reads the practice files only. "
                 "For SAP exports in other formats there is the Lab 1 Runner: auditdatalab.com/lab1-runner")
    return table


bsik, bsak, bkpf, lfa1, lfb1, lfbk, t000 = (read(t) for t in TABLES)
fingerprint = lambda name: hashlib.sha256(open(path(name), "rb").read().replace(b"\r", b"")).hexdigest()

# This version is checked only on the published practice files, so it compares their fingerprints first
PRACTICE_FILES = {
    "BSIK": "e369164f6007c1daa2380287569d00d801638ae004fb7607679f518f8e7f914b",
    "BSAK": "f0fed192c6766045b5ef6613fde89012256db98f0c79d73733bc3cda03616de1",
    "BKPF": "80685be9d5b85023bedda891a9f221ef926b4486fe5f4b46a080e16ff6b39856",
    "LFA1": "a0744f4d0e07343a08cd3362c6bf02281a328ba2d1b6200bcdb7c34710fe1f9d",
    "LFB1": "a233f9e32f9abc4a3694d3c592d5d128451cfdad483b93fbadc414c6e7d8b05e",
    "LFBK": "54953d3ab0d15896399abede3354bd95da9e1926df8bf5a799dbdea9bab74e61",
    "T000": "8b6602757a4a5fa157a9b7d990a3bb2907d3bf4e5c36eb43d4a0af8ba18f09d4",
}
IS_PRACTICE_DATA = all(fingerprint(t) == PRACTICE_FILES[t] for t in TABLES)
NOTICE = ("NOT VALIDATED FOR THESE FILES. This is the learning version of the Lab 1 test, checked only on the WaterGlint practice data. "
          "It does not check your files, your settings or completeness, so its result on other files is not validated and is not fit "
          "for an audit file. For your own SAP data there is the Lab 1 Runner: auditdatalab.com/lab1-runner")
print("Audit Data Lab | Lab 1: Duplicate vendor invoices | learning version")
print(f"Run on {STARTED:%d %b %Y %H:%M} | Python {platform.python_version()} | pandas {pd.__version__}")
if not IS_PRACTICE_DATA:
    print(NOTICE)
print("Rows read: " + ", ".join(f"{t} {len(d):,}" for t, d in zip(TABLES, (bsik, bsak, bkpf, lfa1, lfb1, lfbk, t000))))
print()
print("The test")

# Step 1: open (BSIK) and cleared (BSAK) vendor lines, with the document header (BKPF) next to each line
KEY = ["BUKRS", "GJAHR", "BELNR"]
lines = pd.concat([bsik, bsak], ignore_index=True).merge(bkpf[KEY + ["USNAM", "STBLG"]], on=KEY, how="left")
for c in ("BLDAT", "CPUDT"):
    lines[c] = pd.to_datetime(lines[c])
for c in ("WRBTR", "DMBE2"):
    lines[c] = lines[c].astype(float)
# WRBTR is the amount as invoiced, DMBE2 the same amount in the group currency
GROUP = t000.MWAER.iloc[0]
lines["GROUP_AMOUNT"] = lines.WRBTR.where(lines.WAERS == GROUP, lines.DMBE2).round(2)
lines["DOC"] = lines.BUKRS + "|" + lines.GJAHR + "|" + lines.BELNR
population = v = lines[lines.BLART.isin(INVOICES)]
step("Step 1  vendor invoice lines in the period (KR, RE)", len(v), "lines")

# Steps 2 and 3: leave out reversals and credit notes
reversals = int((v.STBLG != "").sum())
v = v[v.STBLG == ""]
step("Step 2  reversed and reversal documents removed", reversals, "lines")
credit_lines = int((v.SHKZG == "S").sum())
v = v[v.SHKZG != "S"].copy()
step("Step 3  credit notes removed", credit_lines, "lines")
tested = len(v)
step("vendor invoice lines tested in the period", tested, "lines")


# Step 4: adjust the reference: capitals, letters and digits only, letter O read as zero, no leading zeros
def adjust(reference):
    return "".join(c for c in reference.upper() if c.isalnum()).replace("O", "0").lstrip("0")


v["REF"] = v.XBLNR.map(adjust)
step("Step 4  invoice lines with an empty reference", int((v.REF == "").sum()), "lines")

# Step 5: one supplier for vendor accounts that share a tax number or a bank account
supplier = {l: l for l in lfa1.LIFNR}


def find(account):
    while supplier[account] != account:
        account = supplier[account]
    return account


lfbk["ACCOUNT"] = lfbk.BANKS + "|" + lfbk.BANKL + "|" + lfbk.BANKN
for shared in (lfa1[lfa1.STCD1 != ""].groupby("STCD1").LIFNR, lfbk[lfbk.BANKN != ""].groupby("ACCOUNT").LIFNR):
    for _, accounts in shared:
        for other in list(accounts)[1:]:
            a, b = find(accounts.iloc[0]), find(other)
            supplier[max(a, b)] = min(a, b)
v["SUPPLIER"] = v.LIFNR.map(find)
size = pd.Series([find(l) for l in supplier]).value_counts()
step("Step 5  vendor accounts that share a tax number or bank account with another account",
     sum(size[find(l)] > 1 for l in set(v.LIFNR)), "accounts")

# Step 6: recurring charges: same supplier, amount, currency and reference in 3 or more months.
# One invoice a month is expected, so only a month with two of them counts.
SAME = ["SUPPLIER", "WRBTR", "WAERS", "REF"]
v["MONTH"] = v.BLDAT.dt.strftime("%Y%m")
v["RECURRING"] = v.groupby(SAME).MONTH.transform("nunique") >= RECURRING_MONTHS
charges = v[v.RECURRING]
once = v[~v.RECURRING]


def pairs(left, on):
    p = left.merge(left, on=on)
    return p[p.DOC_x < p.DOC_y].copy()


p_recurring = pairs(charges, SAME + ["MONTH"]).assign(HOW="recurring")
step(f"Step 6  recurring charges (same amount and reference in {RECURRING_MONTHS} or more months)", charges.groupby(SAME).ngroups, "series")
step("invoice lines in those series", len(charges), "lines")
step("posted twice in one month (exceptions)", len(p_recurring), "pairs")


# Step 7: compare every two invoices with the same supplier, amount and currency, dates at most WINDOW_DAYS apart
def compare(a, b, days):
    """How two adjusted references match, or None."""
    if a == b:
        return "same"
    if min(len(a), len(b)) >= MIN_LENGTH:
        if len(a) != len(b) and (a in b or b in a):
            return "contained"                      # INV-67677 and INV-67677K
        differ = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
        if days and len(a) == len(b) and len(differ) == 2 and differ[1] == differ[0] + 1 \
                and a[differ[0]] == b[differ[1]] and a[differ[1]] == b[differ[0]]:
            return "swapped"                        # 25196 and 25169
    digits_a, digits_b = re.sub(r"\D", "", a), re.sub(r"\D", "", b)
    if days == 0 and digits_a == digits_b and len(digits_a) >= MIN_LENGTH:
        return "digits"                             # the same number behind other letters
    return None


p = pairs(once, ["SUPPLIER", "WRBTR", "WAERS"])
p["DAYS"] = (p.BLDAT_x - p.BLDAT_y).abs().dt.days
p = p[p.DAYS <= WINDOW_DAYS]
p["HOW"] = [compare(a, b, d) for a, b, d in zip(p.REF_x, p.REF_y, p.DAYS)]
p = p[p.HOW.notna()]
count = p.HOW.value_counts()
step(f"Step 7  same reference within {WINDOW_DAYS} days", int(count.get("same", 0)), "pairs")
step(f"Step 7b near reference, one reference in the other within {WINDOW_DAYS} days", int(count.get("contained", 0)), "pairs")
step(f"Step 7b near reference, 2 characters swapped 1 to {WINDOW_DAYS} days apart", int(count.get("swapped", 0)), "pairs")
step("Step 7c same date, same digits in the reference", int(count.get("digits", 0)), "pairs")
p = pd.concat([p, p_recurring], ignore_index=True)
p["PAIR_AMOUNT"] = p[["GROUP_AMOUNT_x", "GROUP_AMOUNT_y"]].max(axis=1)
small = p[p.PAIR_AMOUNT < MIN_AMOUNT]
p = p[p.PAIR_AMOUNT >= MIN_AMOUNT]
step(f"Step 7d pairs below the amount threshold ({GROUP} {MIN_AMOUNT:,.2f}), left out", len(small), "pairs")

# Step 8: what cleared each invoice. Paid means cleared by a payment document (KZ or ZP).
# The practice data holds one fiscal year, so company code and number find the clearing document.
doc_type = dict(zip(zip(bkpf.BUKRS, bkpf.BELNR), bkpf.BLART))
v["CLEARED_BY"] = [doc_type.get(k, "") for k in zip(v.BUKRS, v.AUGBL)]
v["PAID"] = v.CLEARED_BY.isin(PAYMENTS)
paid = dict(zip(v.DOC, v.PAID))
step("Step 8  both invoices paid", sum(paid[x] and paid[y] for x, y in zip(p.DOC_x, p.DOC_y)), "pairs")

# Step 9: how many active vendor records have SAP's duplicate check switched off (LFB1 REPRF)
active = lfb1.merge(lfa1[["LIFNR", "SPERR", "LOEVM"]], on="LIFNR", suffixes=("", "_ALL"))
active = active[(active.SPERR == "") & (active.SPERR_ALL == "") & (active.LOEVM == "")]
no_check = int((active.REPRF == "").sum())
step("Step 9  active vendor records without the duplicate check flag (LFB1 REPRF)",
     f"{no_check:,} of {len(active):,} = {no_check / len(active):.1%}", "")

# ------------------------------------------------------------------ cases: invoices linked by shared pairs
case_of = {}


def root(doc):
    while case_of.setdefault(doc, doc) != doc:
        doc = case_of[doc]
    return doc


how = {}
for x, y in zip(p.DOC_x, p.DOC_y):
    case_of[root(y)] = root(x)
for x, h in zip(p.DOC_x, p.HOW):
    how.setdefault(root(x), set()).add(h)
det = v[v.DOC.isin(set(p.DOC_x) | set(p.DOC_y))].copy()
det["GROUP"] = det.DOC.map(root)
names, tax = lfa1.set_index("LIFNR").NAME1, lfa1.set_index("LIFNR").STCD1
det["NAME"] = det.LIFNR.map(names)
det["CREATED"] = pd.to_datetime(det.LIFNR.map(lfa1.set_index("LIFNR").ERDAT))
det["CHECK"] = ["on" if f else "off" for f in pd.MultiIndex.from_frame(det[["LIFNR", "BUKRS"]]).map(
    lfb1.set_index(["LIFNR", "BUKRS"]).REPRF.to_dict().get)]
by_credit_note = set(zip(*(lines[lines.BLART.isin(CREDIT_NOTES) & (lines.AUGBL != "")][c] for c in ("BUKRS", "AUGBL", "AUGDT"))))


def state(r):
    if r.PAID:
        return "paid"
    if r.AUGBL and (r.BUKRS, r.AUGBL, r.AUGDT) in by_credit_note:
        return "cleared with a supplier credit note, not paid"
    if r.AUGBL:
        return f"cleared without payment ({r.CLEARED_BY})"
    return f"open, payment block {r.ZLSPR}" if r.ZLSPR else "open, not blocked"


det["STATE"] = [state(r) for r in det.itertuples()]
det = det.sort_values(["DOC"])

STATUS = ["Paid more than once",
          "Posted twice, not paid twice: still open and not blocked. Block before the next payment run",
          "Posted twice, not paid twice: on payment block. Confirm, then reverse the copy before the block is lifted",
          "Posted twice, not paid twice: cleared without payment. Check what it was cleared with",
          "Posted twice, not paid twice: already corrected with a credit note from the supplier"]
credits = lines[lines.BLART.isin(CREDIT_NOTES) & (lines.SHKZG == "S")]
rows = []
for group, g in det.groupby("GROUP"):
    n_paid, amount, amount_group = int(g.PAID.sum()), g.WRBTR.iloc[0], g.GROUP_AMOUNT.max()
    rest = g.STATE[~g.PAID]
    if n_paid >= 2:
        urgency = 0
    elif (rest == "open, not blocked").any():
        urgency = 1
    elif rest.str.startswith("open, payment block").any():
        urgency = 2
    else:
        urgency = 4 if rest.str.startswith("cleared with a supplier credit note").all() else 3
    # money paid more than once: everything paid less the one invoice that was due
    paid_lines = g[g.PAID]
    excess = round(paid_lines.WRBTR.sum() - paid_lines.WRBTR.max(), 2) if n_paid > 1 else 0.0
    excess_group = round(paid_lines.GROUP_AMOUNT.sum() - paid_lines.GROUP_AMOUNT.max(), 2) if n_paid > 1 else 0.0
    # did the supplier already give the money back with a later credit note of the same amount?
    back = credits[credits.LIFNR.isin(g.LIFNR) & (credits.BUKRS == g.BUKRS.iloc[0]) & (credits.WRBTR == amount)
                   & (credits.WAERS == g.WAERS.iloc[0]) & (credits.BLDAT > g.BLDAT.max())] if urgency == 0 else credits[:0]
    credited = amount if len(back) else 0.0
    rows.append(dict(GROUP=group, URGENCY=urgency, NEAR=not how[group] & {"same", "recurring"}, STATUS=STATUS[urgency],
                     SUPPLIER=", ".join(sorted(set(g.NAME))), VENDORS=", ".join(sorted(set(g.LIFNR))), BUKRS=g.BUKRS.iloc[0],
                     WAERS=g.WAERS.iloc[0], AMOUNT=amount, AMOUNT_GROUP=amount_group, EXCESS=excess, EXCESS_GROUP=excess_group,
                     CREDITED=credited, CREDITED_GROUP=round(credited * amount_group / amount, 2), INVOICES=len(g), PAID=n_paid))
# paid more than once first; in each part the same references before the near ones, then the largest amount
cases = pd.DataFrame(rows).sort_values(["URGENCY", "NEAR", "EXCESS_GROUP", "AMOUNT_GROUP"], ascending=[True, True, False, False])
cases["CASE"] = range(1, len(cases) + 1)
det["CASE"] = det.GROUP.map(cases.set_index("GROUP").CASE)
det = det.sort_values(["CASE", "BLDAT", "BELNR", "GJAHR", "BUKRS"])

# ------------------------------------------------------------------ why SAP did not stop it
# SAP's check compares company code, vendor, currency, invoice date and reference, typed exactly the same.
joined = lambda xs: " and ".join(xs) if len(xs) < 3 else ", ".join(xs[:-1]) + " and " + xs[-1]


def why_sap_missed_it(g):
    unique = lambda c: list(dict.fromkeys(g[c]))
    dates, refs, accounts = unique("BLDAT"), unique("XBLNR"), unique("LIFNR")
    why = []
    if len(dates) > 1:
        why.append(f"invoice date differs ({joined([f'{d:%d %b %Y}' for d in dates])})")
    if len(refs) > 1:
        quoted = [f'"{r}"' for r in refs]
        why.append(f"reference typed differently ({joined(quoted)})")
    if len(accounts) > 1:
        link = "same tax number" if tax[accounts[0]] and len({tax[a] for a in accounts}) == 1 else "same bank account"
        why.append(f"one supplier, {len(accounts)} vendor accounts ({joined(accounts)}, {link})")
    off = (g.CHECK == "off").any()
    if off and not why:
        return "Check switched off", "Check switched off. Otherwise an exact copy: SAP would have caught it."
    if off:
        return "Missed even with the check on", "Check switched off. Even with it on, SAP would miss it: " + "; ".join(why) + "."
    if why:
        return "Missed even with the check on", "Check on, but " + "; ".join(why) + "."
    return "Check on, exact copy posted", ("Check on and an exact copy. SAP's standard check normally warns in this case, "
                                           "so the warning was most likely confirmed when the second invoice was posted.")


def differs(first, r):
    d = [t for t, c in (("vendor account", "LIFNR"), ("reference", "XBLNR"), ("invoice date", "BLDAT")) if getattr(first, c) != getattr(r, c)]
    return ", ".join(d) if d else "nothing: an exact copy"


sap, differ = {}, []
for case, g in det.groupby("CASE"):
    sap[case] = why_sap_missed_it(g)
    invoices = list(g.itertuples())
    differ += ["first invoice of the case"] + [differs(invoices[0], r) for r in invoices[1:]]
det["DIFFERS"] = differ
cases["SAP_CHECK"] = cases.CASE.map(lambda c: sap[c][0])
cases["WHY"] = cases.CASE.map(lambda c: sap[c][1])

# ------------------------------------------------------------------ the answer key (practice data only)
key_file = os.path.join(IN, "..", "ANSWER_KEY", "answer_key.csv")
KEYED = IS_PRACTICE_DATA and os.path.exists(key_file)
if KEYED:
    k = pd.read_csv(key_file, dtype=str, keep_default_na=False)
    k = k[(k.TEST == "A01_DUPLICATE_INVOICE") & k.VERDICT.isin(["REAL", "LOOK_ALIKE"])]
    answer = {(b, n): "Real duplicate" if verdict == "REAL" else "Look alike, " + detail[0].lower() + detail[1:]
              for b, n, verdict, detail in zip(k.BUKRS, k.BELNR, k.VERDICT, k.DETAIL)}
    det["ANSWER"] = [answer.get(x, "") for x in zip(det.BUKRS, det.BELNR)]
    cases["ANSWER"] = cases.CASE.map(det.groupby("CASE").ANSWER.agg(
        lambda a: "Real duplicate" if (a == "Real duplicate").any() else a.iloc[0].split(":")[0]))

# ------------------------------------------------------------------ findings


def money_text(df, c):
    posted = [(cur, x) for cur, x in df.groupby("WAERS")[c].sum().items() if x > 0]
    if not posted:
        return "nothing"
    total = f"{GROUP} {df[c + '_GROUP'].sum():,.2f}"
    return total if [cur for cur, _ in posted] == [GROUP] else total + " (as posted: " + ", ".join(f"{cur} {x:,.2f}" for cur, x in posted) + ")"


twice = cases[cases.URGENCY == 0]
print()
print("FINDINGS (potential, until confirmed with the control owner)")
print(f"  {len(cases)} potential duplicate cases ({len(det)} invoices). {len(twice)} paid more than once: {money_text(twice, 'EXCESS')}.")
SAP_RESULT = (("Check switched off", "exact copies at vendors where SAP's duplicate check is switched off"),
              ("Check on, exact copy posted", "exact copies at vendors with the check on: the warning was most likely confirmed"),
              ("Missed even with the check on", "would slip through SAP's check even when it is switched on"))
for name, text in SAP_RESULT:
    print(f"  {int((cases.SAP_CHECK == name).sum()):>4} cases {text}")
print(f"  Suppliers already credited {int((cases.CREDITED > 0).sum())} cases: {money_text(cases, 'CREDITED')}.")
if KEYED:
    n_real = int((cases.ANSWER == "Real duplicate").sum())
    print(f"  Answer key of the practice data: {n_real} cases are real duplicates, {len(cases) - n_real} are look alikes.")

# ------------------------------------------------------------------ the Excel file
cases["ON"] = ["off" if w.startswith("Check switched off") else "on" for w in cases.WHY]
SUMMARY = {"CASE": "CASE", "ANSWER": "ANSWER KEY", "WHY": "WHY SAP DID NOT STOP IT", "ON": "SAP CHECK FOR THIS VENDOR", "SUPPLIER": "SUPPLIER",
           "EXCESS_GROUP": f"PAID MORE THAN ONCE ({GROUP})", "EXCESS": "PAID MORE THAN ONCE", "STATUS": "PAYMENT STATUS",
           "CREDITED_GROUP": f"CREDITED BY THE SUPPLIER ({GROUP})", "CREDITED": "CREDITED BY THE SUPPLIER", "AMOUNT": "AMOUNT",
           "WAERS": "CURRENCY", "VENDORS": "VENDOR ACCOUNTS (LIFNR)", "BUKRS": "COMPANY CODE", "INVOICES": "INVOICES", "PAID": "INVOICES PAID"}
DETAILS = {"CASE": "CASE", "ANSWER": "ANSWER KEY", "NAME": "NAME", "BUKRS": "COMPANY CODE (BUKRS)", "LIFNR": "VENDOR (LIFNR)", "WAERS": "CURRENCY (WAERS)",
           "BLDAT": "INVOICE DATE (BLDAT)", "XBLNR": "REFERENCE (XBLNR)", "WRBTR": "AMOUNT (WRBTR)", "SGTXT": "TEXT (SGTXT)", "CHECK": "DUPLICATE CHECK (REPRF)",
           "DIFFERS": "DIFFERS FROM THE FIRST INVOICE", "STATE": "THIS INVOICE", "ZLSPR": "PAYMENT BLOCK (ZLSPR)", "BELNR": "DOCUMENT (BELNR)",
           "BLART": "TYPE (BLART)", "AUGBL": "CLEARING DOCUMENT (AUGBL)", "CLEARED_BY": "CLEARING TYPE", "CPUDT": "ENTERED ON (CPUDT)",
           "USNAM": "ENTERED BY (USNAM)", "CREATED": "VENDOR CREATED ON (ERDAT)"}
summary, details = (d[[c for c in names if c in d.columns]].rename(columns=names) for d, names in ((cases, SUMMARY), (det, DETAILS)))
sha = lambda file: hashlib.sha256(open(file, "rb").read()).hexdigest()
script = os.path.abspath(__file__)
log = [("RUN", "", "", ""), ("", "Test", "Lab 1: Duplicate vendor invoices, learning version", ""), ("", "Script", os.path.basename(script), sha(script)),
       ("", "Run on", f"{STARTED:%d %b %Y %H:%M}", ""), ("", "Software", f"Python {platform.python_version()}, pandas {pd.__version__}", ""),
       ("", "Settings", f"Window {WINDOW_DAYS} days, recurring from {RECURRING_MONTHS} months, smallest amount {GROUP} {MIN_AMOUNT}", ""),
       ("INPUT FILES", "FILE", "ROWS READ", "SHA256 FINGERPRINT")]
log += [("", t + ".csv", len(d), sha(path(t))) for t, d in zip(TABLES, (bsik, bsak, bkpf, lfa1, lfb1, lfbk, t000))]
log += [("STEPS", "WHAT THE TEST DID", "COUNT", "UNIT")] + [("", *s) for s in STEPS]
log += [("RESULT", "FIGURE", "VALUE", "UNIT"), ("", "Potential duplicate cases", len(cases), "cases"), ("", "Invoices in these cases", len(det), "invoices"),
        ("", "Cases paid more than once", len(twice), "cases"), ("", "Paid more than once", round(float(cases.EXCESS_GROUP.sum()), 2), GROUP),
        ("", "Already credited by the suppliers", round(float(cases.CREDITED_GROUP.sum()), 2), GROUP)]
log += [("", "Cases: " + text, int((cases.SAP_CHECK == name).sum()), "cases") for name, text in SAP_RESULT]

ORANGE, SHADE = PatternFill("solid", start_color="C4613A"), PatternFill("solid", start_color="F3E6DF")
WIDTHS = {"CASE": 7, "WHY SAP DID NOT STOP IT": 60, "ANSWER KEY": 32, "SUPPLIER": 30, "PAYMENT STATUS": 34, "NAME": 30, "TEXT (SGTXT)": 40,
          "DIFFERS FROM THE FIRST INVOICE": 26, "THIS INVOICE": 26, "REFERENCE (XBLNR)": 20}


def head(cells):
    for c in cells:
        c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), ORANGE, Alignment(wrap_text=True, vertical="top")


with pd.ExcelWriter(OUT, engine="openpyxl", datetime_format="DD.MM.YYYY") as xl:
    for name, table in (("Summary", summary), ("Details", details)):
        table.to_excel(xl, sheet_name=name, index=False)
        ws = xl.sheets[name]
        ws.freeze_panes, ws.auto_filter.ref = "B2", ws.dimensions
        head(ws[1])
        for i, column in enumerate(table.columns, 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = WIDTHS.get(column, 16)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(c.value, float):
                    c.number_format = "#,##0.00"
                if isinstance(c.value, datetime):
                    c.number_format = "DD.MM.YYYY"
                if row[0].value % 2:   # every second case is shaded
                    c.fill = SHADE
    ws = xl.book.create_sheet("Run log")
    for row in log:
        ws.append(row)
        if row[0]:
            head(ws[ws.max_row])
        else:
            for c in ws[ws.max_row]:
                c.alignment = Alignment(wrap_text=c.column < 4, vertical="top")
                c.number_format = "#,##0.00" if isinstance(c.value, float) else "#,##0"
    for column, width in zip("ABCD", (14, 60, 34, 70)):
        ws.column_dimensions[column].width = width
    if not IS_PRACTICE_DATA:
        ws = xl.book.create_sheet("NOT VALIDATED", 0)
        ws["A1"], ws["A1"].font, ws["A1"].alignment = NOTICE, Font(bold=True, color="C4613A", size=13), Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions["A"].width, ws.row_dimensions[1].height, xl.book.active = 110, 110, 0
print()
print(f"Saved {OUT}. All cases are potential duplicates: confirm each one with the control owner before you report it.")
