"""
Lab 2 test: duplicate manual journal entries in SAP.

The learning version, for the WaterGlint practice data. It reads four SAP tables, finds the manual journals that were
posted more than once and saves them in lab2_duplicate_journals.xlsx (sheets Summary, Details and Run log).
Run:  python solution.py FOLDER_WITH_THE_CSV_FILES
"""
import hashlib, os, platform, sys
from datetime import datetime
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

# Settings you can change: the transactions (BKPF TCODE) that define a manual journal
MANUAL = """FB01 FB01L F-02 ABF1 ABF1L FB50 FB50L FB05 FB05L F-04 F-30 F-51 F-21 F-42 FBR1 FBR2 FBS1
            FBV0 FBVB FBV1 FV50 FV50L F-65 FB11 FB41 FBB1 F-05""".split()
# Known, but not tested: invoices, payments, clearing, cash journal, programs. Move a code to MANUAL to test it too
NOT_TESTED = """FB60 FB65 FB10 F-41 F-43 MIRO FB70 FB75 F-22 F-27 F-53 F-28 F-07 F-48 F-29 F-39 F-44 F-54 F-32 F-03 F-06
                F-18 F-26 F-58 FB1S FB1K FB1D FBCJ F110 F.13 FBD5 F.14 F.81 FB08 F.80""".split()

ACCOUNTING = ["BKPF", "BKPFF"]      # reference procedures (BKPF AWTYP) of accounting itself, typed or uploaded
REVERSAL = ["FB08", "F.80"]         # a journal reversed with one of these is cleared
OUT = "lab2_duplicate_journals.xlsx"
STARTED = datetime.now()
STEPS = []


def step(label, count, unit):
    STEPS.append((label, count, unit))
    print(f"  {label}: {count:,} {unit}")


# ------------------------------------------------------------------ read the tables
IN = sys.argv[1] if len(sys.argv) > 1 else next((f for f in ("waterglint_practice_data/INPUTS", "INPUTS") if os.path.isdir(f)), "INPUTS")
FIELDS = {"BKPF": "BUKRS BELNR GJAHR BLART BUDAT MONAT CPUDT CPUTM USNAM TCODE XBLNR BKTXT WAERS STBLG STJAH AWTYP STODT",
          "BSEG": "BUKRS BELNR GJAHR BUZEI SHKZG WRBTR DMBE2 HKONT LIFNR KUNNR KOSTL SGTXT XAUTO",
          "SKAT": "SPRAS SAKNR TXT50", "T000": "MWAER"}
path = lambda name: os.path.join(IN, name + ".csv")


def read(name):
    if not os.path.exists(path(name)):
        sys.exit(f"Stopped: {path(name)} is missing.")
    table = pd.read_csv(path(name), dtype=str, keep_default_na=False)
    missing = [f for f in FIELDS[name].split() if f not in table.columns]
    if missing:
        sys.exit(f"Stopped: {name}.csv has no column {', '.join(missing)}. This learning version reads the practice files only. "
                 "For SAP exports in other formats there is the Lab 2 Runner: auditdatalab.com/lab2-runner")
    return table[FIELDS[name].split()]


bkpf, bseg, skat, t000 = (read(t) for t in FIELDS)
fingerprint = lambda name: hashlib.sha256(open(path(name), "rb").read().replace(b"\r", b"")).hexdigest()

# This version is checked only on the published practice files, so it compares their fingerprints first
PRACTICE_FILES = {
    "BKPF": "80685be9d5b85023bedda891a9f221ef926b4486fe5f4b46a080e16ff6b39856",
    "BSEG": "cc1d5a08eead21391f8baa96e5c0d1733041768c9ce02a93e76b51ea7a57d924",
    "SKAT": "76e0a4d8addbc811a8b294be28e44ad2433926340d8bdbfbef7612f47eb2afd2",
    "T000": "8b6602757a4a5fa157a9b7d990a3bb2907d3bf4e5c36eb43d4a0af8ba18f09d4",
}
IS_PRACTICE_DATA = all(fingerprint(t) == PRACTICE_FILES[t] for t in FIELDS)
NOTICE = ("NOT VALIDATED FOR THESE FILES. This is the learning version of the Lab 2 test, checked only on the WaterGlint practice data. "
          "It does not check your files, your settings or completeness, so its result on other files is not validated and is not fit "
          "for an audit file. For your own SAP data there is the Lab 2 Runner: auditdatalab.com/lab2-runner")
print("Audit Data Lab | Lab 2: Duplicate manual journal entries | learning version")
print(f"Run on {STARTED:%d %b %Y %H:%M} | Python {platform.python_version()} | pandas {pd.__version__}")
if not IS_PRACTICE_DATA:
    print(NOTICE)
print("Rows read: " + ", ".join(f"{t} {len(d):,}" for t, d in zip(FIELDS, (bkpf, bseg, skat, t000))))
print()
print("The test")

# Step 1: the manual journals, by transaction. Uploads and robots leave the transaction blank, but so do other parts of SAP
# (payroll, sales): AWTYP says which part made the document
KEY = ["BUKRS", "GJAHR", "BELNR"]
step("Step 1  documents in the period", len(bkpf), "documents")
blank = bkpf.TCODE == ""
listed, uploaded = bkpf.TCODE.isin(MANUAL), blank & bkpf.AWTYP.isin(ACCOUNTING)
step("        with a transaction on the list of manual journals", int(listed.sum()), "documents")
step("        without a transaction, from accounting (upload or interface)", int(uploaded.sum()), "documents")
step("        without a transaction, from another part of SAP: left out", int((blank & ~uploaded).sum()), "documents")
j = bkpf[listed | uploaded].copy()

# Step 2: leave out journals where SAP created every line (XAUTO). One typed line is enough to stay in the test
lines = bseg.merge(j[KEY], on=KEY)
typed = lines[lines.XAUTO != "X"][KEY].drop_duplicates()
before = len(j)
j = j.merge(typed, on=KEY)
step("Step 2  every line created by SAP: removed", before - len(j), "documents")

# Step 3: leave out reversed journals. An accrual from FBS1 carries a reversal date (STODT), and program F.81 reverses it in the
# next month. That is normal and does not correct a duplicate, so it stays in the test, unless FB08 or F.80 reversed it
reversing = set(bkpf[bkpf.TCODE.isin(REVERSAL)][["BUKRS", "STJAH", "STBLG"]].itertuples(index=False, name=None))
by_hand = pd.Series([k in reversing for k in j[KEY].itertuples(index=False, name=None)], index=j.index)
is_reversed = (j.STBLG != "") & ((j.STODT == "") | by_hand)
step("Step 3  reversed journals: removed", int(is_reversed.sum()), "documents")
j = j[~is_reversed].copy()
lines = lines.merge(j[KEY], on=KEY)
step("        manual journals tested", len(j), "documents")
step("        with journal lines", len(lines), "lines")

# Step 4: write each line as one text, sort the lines of a journal, join them and compare. The order of typing does not matter,
# and an amount cannot slip to another account
GROUP = t000.MWAER.iloc[0]
lines["WRBTR"] = lines.WRBTR.astype(float).round(2)
lines["DMBE2"] = lines.DMBE2.astype(float).round(2)
text = lambda side: (lines.HKONT + "|" + side + "|" + lines.WRBTR.map("{:.2f}".format) + "|" + lines.KOSTL + "|" + lines.LIFNR + "|" + lines.KUNNR)
lines["LINE"], lines["OPPOSITE"] = text(lines.SHKZG), text(lines.SHKZG.map({"S": "H", "H": "S"}))
for column in ("LINE", "OPPOSITE"):
    joined = lines.sort_values(KEY + [column]).groupby(KEY)[column].agg(";".join).rename("ALL_" + column + "S")
    j = j.merge(joined.reset_index(), on=KEY)
sides = lines.assign(D=lines.SHKZG == "S", C=lines.SHKZG == "H").groupby(KEY)[["D", "C"]].sum().reset_index()
j = j.merge(sides, on=KEY)
debit = lines[lines.SHKZG == "S"].groupby(KEY).agg(AMOUNT=("WRBTR", "sum"), AMOUNT_GROUP=("DMBE2", "sum")).round(2).reset_index()
j = j.merge(debit, on=KEY, how="left")
j["AMOUNT_GROUP"] = j.AMOUNT.where(j.WAERS == GROUP, j.AMOUNT_GROUP)

# Two or more journals with the same company code, currency, posting date and the same complete set of lines
SAME = ["BUKRS", "WAERS", "BUDAT", "ALL_LINES"]
det = j[j.duplicated(SAME, keep=False)].copy()
det["GROUP_NO"] = det.groupby(SAME).ngroup()
step("Step 4  potential duplicates: same posting date, same complete set of lines", det.GROUP_NO.nunique(), "cases")
period = ["BUKRS", "WAERS", "GJAHR", "MONAT", "ALL_LINES"]
more = int(j[j.duplicated(period, keep=False)].groupby(period).BUDAT.nunique().gt(1).sum())
step("        same lines on different posting dates of one period: only counted", more, "cases")

# ------------------------------------------------------------------ the cases
for c in ("BUDAT", "CPUDT"):
    det[c] = pd.to_datetime(det[c])
det["ENTERED"] = pd.to_datetime(det.CPUDT.dt.strftime("%Y-%m-%d") + " " + det.CPUTM)
det = det.sort_values(["GROUP_NO", "ENTERED", "BELNR"])
det["DOC"] = det.BUKRS + "|" + det.GJAHR + "|" + det.BELNR
j["ENTERED"] = pd.to_datetime(j.CPUDT + " " + j.CPUTM)

ORIGIN = {"FBV0": "parked first, then posted", "FBVB": "parked first, then posted", "FBV1": "parked first, then posted",
          "FBR1": "copied from another document", "FBR2": "copied from another document",
          "FBS1": "accrual with a reversal date", "": "upload or interface"}
det["ORIGIN"] = det.TCODE.map(ORIGIN).fillna("typed")
together = lambda xs: xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
unique = lambda xs: list(dict.fromkeys(xs))


def apart(first, second):
    minutes = int((second - first).total_seconds() // 60)
    days = (second.normalize() - first.normalize()).days
    if days:
        return f"{days} day{'s' if days > 1 else ''} later"
    if minutes >= 120:
        return f"{minutes // 60} hours later the same day"
    return f"{minutes} minutes later" if minutes > 1 else "within two minutes"


def what_to_see(g):
    users, origins = unique(g.USNAM), unique(g.ORIGIN)
    who = f"Entered by {together(users)}" if len(users) > 1 else f"Entered {'twice' if len(g) == 2 else f'{len(g)} times'} by {users[0]}"
    said = [f"{who}, the second one {apart(g.ENTERED.iloc[0], g.ENTERED.iloc[1])}"]
    if origins != ["typed"]:
        said.append("How: " + (together(origins) if len(origins) > 1 else f"{origins[0]}, each time"))
    for a in g[g.STBLG != ""].itertuples():
        others = [n for n in g.BELNR if n != a.BELNR]
        said.append(f"Accrual {a.BELNR} is already reversed ({a.STBLG}). Check {together(others)}, which is not"
                    if (g.STBLG != "").sum() == 1 else f"Accrual {a.BELNR} is already reversed ({a.STBLG})")
    texts = unique(g.BKTXT)
    said.append("Same header text" if len(texts) == 1 else "Header texts differ: " + together([f'"{t}"' for t in texts]))
    return ". ".join(said) + "."


rows = []
for number, g in det.groupby("GROUP_NO"):
    first = g.iloc[0]
    # was a copy taken out later with an opposite journal, without a link in SAP?
    back = j[(j.BUKRS == first.BUKRS) & (j.WAERS == first.WAERS) & (j.ALL_OPPOSITES == first.ALL_LINES) & (j.ENTERED > g.ENTERED.iloc[1])]
    copies, taken = len(g) - 1, min(len(back), len(g) - 1)
    status = ("Open: confirm with the person who posted, then reverse the extra journal" if taken == 0 else
              f"Already corrected by hand with an opposite journal ({together(list(back.BELNR[:taken]))}). Confirm that it belongs to this case")
    rows.append(dict(GROUP_NO=number, OPEN=copies - taken, STATUS=status, SEE=what_to_see(g), BUKRS=first.BUKRS, BUDAT=first.BUDAT, WAERS=first.WAERS,
                     AMOUNT=first.AMOUNT, TWICE=round(first.AMOUNT * copies, 2), TWICE_GROUP=round(first.AMOUNT_GROUP * copies, 2),
                     BACK_GROUP=round(first.AMOUNT_GROUP * taken, 2), JOURNALS=len(g), TEXT=first.BKTXT, LINES=f"{first.D} debit, {first.C} credit",
                     NUMBERS=", ".join(g.BELNR), USERS=", ".join(unique(g.USNAM))))
cases = pd.DataFrame(rows, columns=["GROUP_NO", "OPEN", "STATUS", "SEE", "BUKRS", "BUDAT", "WAERS", "AMOUNT", "TWICE", "TWICE_GROUP", "BACK_GROUP",
                                    "JOURNALS", "LINES", "TEXT", "NUMBERS", "USERS"])
# still open first, then the largest amount
cases["DONE"] = cases.OPEN == 0
cases = cases.sort_values(["DONE", "TWICE_GROUP", "BUKRS", "NUMBERS"], ascending=[True, False, True, True])
cases["CASE"] = range(1, len(cases) + 1)
det["CASE"] = det.GROUP_NO.map(cases.set_index("GROUP_NO").CASE)

# ------------------------------------------------------------------ the answer key (practice data only)
key_file = os.path.join(IN, "..", "ANSWER_KEY", "answer_key.csv")
KEYED = IS_PRACTICE_DATA and os.path.exists(key_file)
if KEYED:
    k = pd.read_csv(key_file, dtype=str, keep_default_na=False)
    k = k[(k.TEST == "A10_DUPLICATE_JOURNALS") & k.VERDICT.isin(["REAL", "LOOK_ALIKE"])]
    answer = {(b, n): "Real duplicate" if verdict == "REAL" else "Look alike, " + detail[0].lower() + detail[1:]
              for b, n, verdict, detail in zip(k.BUKRS, k.BELNR, k.VERDICT, k.DETAIL)}
    det["ANSWER"] = [answer.get(x, "Not in the answer key") for x in zip(det.BUKRS, det.BELNR)]
    cases["ANSWER"] = cases.CASE.map(det.groupby("CASE").ANSWER.first())

# ------------------------------------------------------------------ transactions that are on neither list, to review after the run
rest = bkpf[~blank & ~bkpf.TCODE.isin(MANUAL + NOT_TESTED) & bkpf.AWTYP.isin(ACCOUNTING)]
review = [(t, len(g), f"{g.USNAM.nunique()} users" if g.USNAM.nunique() > 1 else f"1 user ({g.USNAM.iloc[0]})",
           "document type " + ", ".join(sorted(g.BLART.unique())) + ", origin " + ", ".join(sorted(g.AWTYP.unique())))
          for t, g in rest.groupby("TCODE")]
HINT = ("Not tested in this run. Several users: people start it, so probably manual. One technical user or very many documents: probably a "
        "program. This is only a hint. Ask: does a person start it, and can that person change amounts, accounts or cost centres? "
        "If yes, add it to MANUAL and run the test again. If no, add it to NOT_TESTED.")

# ------------------------------------------------------------------ findings
print()
print("FINDINGS (potential, until confirmed with the control owner)")
total, back_total = round(float(cases.TWICE_GROUP.sum()), 2), round(float(cases.BACK_GROUP.sum()), 2)
print(f"  {len(cases)} potential duplicate cases ({len(det)} journals).")
print(f"  Booked more than once, before review: {GROUP} {total:,.2f}. Of this already corrected by hand: {GROUP} {back_total:,.2f}.")
if KEYED:
    n_real = int((cases.ANSWER == "Real duplicate").sum())
    n_like = int(cases.ANSWER.str.startswith("Look alike").sum())
    print(f"  Answer key of the practice data: {n_real} cases are real duplicates, {n_like} are look alikes.")
if review:
    print()
    print("TRANSACTIONS TO REVIEW (on neither list)")
    for t, n, users, origin in review:
        print(f"  {t}: {n:,} documents, {users}, {origin}")
    print("  " + HINT)

# ------------------------------------------------------------------ the Excel file
names = skat[skat.SPRAS == "E"].drop_duplicates("SAKNR").set_index("SAKNR").TXT50
d = det[KEY + ["DOC", "CASE", "ENTERED", "BUDAT", "WAERS", "BLART", "USNAM", "TCODE", "ORIGIN", "BKTXT", "XBLNR", "STBLG"]
        + (["ANSWER"] if KEYED else [])].merge(lines, on=KEY)
d["SIDE"], d["ACCOUNT"] = d.SHKZG.map({"S": "Debit", "H": "Credit"}), d.HKONT.map(names).fillna("")
d["BY_SAP"] = d.XAUTO.map({"X": "yes"}).fillna("")
d["TCODE"] = d.TCODE.replace("", "(blank)")
# within a journal the lines stand in the compared order, so equal lines stand at the same place in both journals
d = d.sort_values(["CASE", "ENTERED", "BELNR", "SHKZG", "LINE", "BUZEI"], ascending=[True, True, True, False, True, True])
SUMMARY = {"CASE": "CASE", "ANSWER": "ANSWER KEY", "SEE": "WHAT THE JOURNALS SHOW", "TEXT": "TEXT OF THE FIRST JOURNAL",
           "TWICE_GROUP": f"BOOKED MORE THAN ONCE ({GROUP})", "STATUS": "WHAT TO DO", "BUKRS": "COMPANY CODE", "BUDAT": "POSTING DATE",
           "AMOUNT": "AMOUNT OF ONE JOURNAL", "WAERS": "CURRENCY", "JOURNALS": "JOURNALS", "LINES": "LINES IN ONE JOURNAL", "NUMBERS": "DOCUMENTS", "USERS": "ENTERED BY"}
DETAILS = {"CASE": "CASE", "ANSWER": "ANSWER KEY", "BELNR": "DOCUMENT (BELNR)", "BUKRS": "COMPANY CODE (BUKRS)", "BUDAT": "POSTING DATE (BUDAT)",
           "WAERS": "CURRENCY (WAERS)", "HKONT": "ACCOUNT (HKONT)", "ACCOUNT": "ACCOUNT NAME", "SIDE": "SIDE (SHKZG)", "WRBTR": "AMOUNT (WRBTR)",
           "KOSTL": "COST CENTRE (KOSTL)", "LIFNR": "VENDOR (LIFNR)", "KUNNR": "CUSTOMER (KUNNR)", "SGTXT": "LINE TEXT (SGTXT)",
           "BKTXT": "HEADER TEXT (BKTXT)", "XBLNR": "REFERENCE (XBLNR)", "USNAM": "ENTERED BY (USNAM)", "ENTERED": "ENTERED ON (CPUDT, CPUTM)",
           "TCODE": "TRANSACTION (TCODE)", "ORIGIN": "HOW IT WAS ENTERED", "BLART": "TYPE (BLART)", "STBLG": "REVERSED WITH (STBLG)", "BY_SAP": "LINE CREATED BY SAP (XAUTO)"}
summary, details = (t[[c for c in cols if c in t.columns]].rename(columns=cols) for t, cols in ((cases, SUMMARY), (d, DETAILS)))
sha = lambda file: hashlib.sha256(open(file, "rb").read()).hexdigest()
script = os.path.abspath(__file__)
log = [("RUN", "", "", ""), ("", "Test", "Lab 2: Duplicate manual journal entries, learning version", ""), ("", "Script", os.path.basename(script), sha(script)),
       ("", "Run on", f"{STARTED:%d %b %Y %H:%M}", ""), ("", "Software", f"Python {platform.python_version()}, pandas {pd.__version__}", ""),
       ("", "Tested transactions", " ".join(MANUAL) + ", and blank ones from accounting", ""), ("", "Known, not tested", " ".join(NOT_TESTED), ""),
       ("", "Compared", "Company code, currency, posting date, and every line: account, side, amount, cost centre, vendor, customer", ""),
       ("INPUT FILES", "FILE", "ROWS READ", "SHA256 FINGERPRINT")]
log += [("", t + ".csv", len(x), sha(path(t))) for t, x in zip(FIELDS, (bkpf, bseg, skat, t000))]
log += [("STEPS", "WHAT THE TEST DID", "COUNT", "UNIT")] + [("", s.strip(), n, u) for s, n, u in STEPS]
log += [("RESULT", "FIGURE", "VALUE", "UNIT"), ("", "Potential duplicate cases", len(cases), "cases"), ("", "Journals in these cases", len(det), "journals"),
        ("", "Booked more than once, before review", total, GROUP), ("", "Of this already corrected by hand", back_total, GROUP)]
log += [("TO REVIEW", "TRANSACTION ON NEITHER LIST", "DOCUMENTS", "USERS, DOCUMENT TYPES, ORIGIN")]
log += [("", t, n, f"{users}, {origin}") for t, n, users, origin in review] + [("", HINT if review else "None", "", "")]

ORANGE, SHADE = PatternFill("solid", start_color="C4613A"), PatternFill("solid", start_color="F3E6DF")
WIDTHS = {"CASE": 7, "ANSWER KEY": 34, "WHAT THE JOURNALS SHOW": 52, "TEXT OF THE FIRST JOURNAL": 26, "WHAT TO DO": 40, "DOCUMENTS": 24,
          "ACCOUNT NAME": 30, "LINE TEXT (SGTXT)": 28, "HEADER TEXT (BKTXT)": 26, "HOW IT WAS ENTERED": 26, "ENTERED ON (CPUDT, CPUTM)": 18}


def head(cells):
    for c in cells:
        c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), ORANGE, Alignment(wrap_text=True, vertical="top")


with pd.ExcelWriter(OUT, engine="openpyxl") as xl:
    for name, table in (("Summary", summary), ("Details", details)):
        table.to_excel(xl, sheet_name=name, index=False)
        ws = xl.sheets[name]
        ws.freeze_panes, ws.auto_filter.ref = "B2", ws.dimensions
        head(ws[1])
        for i, column in enumerate(table.columns, 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = WIDTHS.get(column, 16)
        titles = [c.value for c in ws[1]]
        for row in ws.iter_rows(min_row=2):
            for c, title in zip(row, titles):
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if title.startswith("ENTERED ON"):
                    c.number_format = "DD.MM.YYYY HH:MM"
                elif title.startswith("POSTING DATE"):
                    c.number_format = "DD.MM.YYYY"
                elif title.startswith(("AMOUNT", "BOOKED")):
                    c.number_format = "#,##0.00"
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
    for column, width in zip("ABCD", (14, 60, 44, 70)):
        ws.column_dimensions[column].width = width
    if not IS_PRACTICE_DATA:
        ws = xl.book.create_sheet("NOT VALIDATED", 0)
        ws["A1"], ws["A1"].font, ws["A1"].alignment = NOTICE, Font(bold=True, color="C4613A", size=13), Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions["A"].width, ws.row_dimensions[1].height, xl.book.active = 110, 110, 0
print()
print(f"Saved {OUT}. All cases are potential duplicates: confirm each one with the control owner before you report it.")
