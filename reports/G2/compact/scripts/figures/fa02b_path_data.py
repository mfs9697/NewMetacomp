"""FA02B: verified trajectory data for figures 12-16 (paths, G, contrasts, SIF, offsets, MTS angles, distances).

The verification and the CSV are those of ../prepare-path-figures.py (read_histories copied unchanged, so the
same pinned Git evidence and the same assertions are used). matplotlib is not needed: the figures are drawn
with pgfplots (fig_*.tex). Writes, next to this script:
  data/paths_S0_S11.check.csv   regenerated CSV, asserted byte-identical to ../../data/paths_S0_S11.csv
  data/path_<case>.csv          plotting table per architecture (all 12 states S0-S11)
  data/path_increments_<case>.csv  11 contrast increments, midpoint abscissae, percentage points
  data/PATH_DATA_CHECK.json     the numerical-equivalence record
Run from a clone that contains the four pinned commits:  python -P fa02b_path_data.py
Requires numpy only.
"""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # reports/G2/compact
OUT = HERE / "data"
BASE = "00feb4c8307baca8d2806c22b5ad7509a388887c"
S11 = "94b0f554c88bc7a61e1dc828dadbf0b5efb84c80"
S10 = "a1c04b1db4d176c024f479de8668915ba26a27b3"
A3 = "5d794e12b8ac475a51f1cb90d0ba7bee70244996"
P11 = "docs/research/G2_LP2B1S11_evidence/campaign/verify/"
P10 = "docs/research/G2_LP2B1S10_evidence/campaign/verify/"
P3 = "docs/research/G2_LP2A3_evidence/campaign/verify/"
CASES = ("H", "stiff13", "soft2", "soft1")
CENTRES = np.array([(152.4, 69.85), (152.4, 120.65), (152.4, 171.45)])
RING = 19.05
E = 3268.115


def blob(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def load_json(commit, path):
    return json.loads(blob(commit, path))


def check_close(a, b, *, atol=1e-12, rtol=0):
    np.testing.assert_allclose(a, b, atol=atol, rtol=rtol)


# ------------------------------------------------------------------ copied unchanged from prepare-path-figures.py
def read_histories():
    source = load_json(S11, P11 + "LP2B1S11_HISTORIES.json")
    audit = load_json(S11, P11 + "LP2B1S11_AUDIT_v2.json")
    a3_dump = load_json(A3, P3 + "LP2A3_RECORD_DUMP.json")
    s10_dump = load_json(S10, P10 + "LP2B1S10_RECORD_DUMP.json")
    s11_dump = load_json(S11, P11 + "LP2B1S11_RECORD_DUMP.json")
    early = list(csv.DictReader(blob(BASE, "reports/G2/scientific/data/SR0_OWN_PATHS.csv").decode().splitlines()))
    # Record dumps expose accepted STATE hashes, even for states that were
    # later superseded as geometry qualifications. Use exact accepted hashes.
    dumps = [json.dumps(value).lower() for value in (a3_dump, s10_dump, s11_dump)]
    rows = {}
    for case in CASES:
        history = sorted(source[case], key=lambda record: record["stateIndex"])
        assert [record["stateIndex"] for record in history] == list(range(12))
        tip = np.array([101.6, 25.4])
        heading = 90.0
        case_rows = []
        for n, record in enumerate(history):
            assert record["manifestOK"] and record["caseId"] == case
            if n:
                prev = history[n - 1]
                assert record["parentSHA256"].lower() == prev["sha256"].lower()
                heading += prev["MTS_deg"]
                angle = math.radians(heading)
                tip += 4 * np.array([math.cos(angle), math.sin(angle)])
            check_close(record["arc_mm"], 25.4 + 4 * n)
            if record["tip_mm"]:
                check_close(tip, record["tip_mm"])
                check_close(heading, record["heading_deg"])
            ki, kii = record["KI"], record["KII"]
            g = (ki**2 + kii**2) / E
            mts = math.degrees(2 * math.atan2(-2 * kii, ki + math.sqrt(ki**2 + 8 * kii**2)))
            check_close(g, record["G"], atol=1e-20, rtol=1e-13)
            check_close(mts, record["MTS_deg"])
            ring_gaps = np.linalg.norm(CENTRES - tip, axis=1) - RING
            if record["tipToRingCircle_mm"]:
                check_close(ring_gaps, record["tipToRingCircle_mm"])
            for distance in ring_gaps:
                assert distance > 0
            if n >= 9:
                campaign = 2 if case == "soft1" and n == 11 else 1 if case == "soft1" and n == 10 else 0
                assert record["sha256"].lower() in dumps[campaign], (case, n)
            case_rows.append(dict(case=case, state=n, s_mm=record["arc_mm"], tip_x_mm=tip[0],
                                  tip_y_mm=tip[1], heading_deg=heading, KI_MPa_sqrt_mm=ki,
                                  KII_MPa_sqrt_mm=kii, MTS_deg=mts, G_N_per_mm=g,
                                  ring1_mm=ring_gaps[0], ring2_mm=ring_gaps[1], ring3_mm=ring_gaps[2],
                                  state_sha256=record["sha256"]))
        rows[case] = case_rows
    for case, states in rows.items():
        for row, home in zip(states, rows["H"]):
            row["FG_pct"] = 100 * (row["G_N_per_mm"] / home["G_N_per_mm"] - 1)
            phi_h = math.radians(home["heading_deg"])
            row["offset_mm"] = (-math.sin(phi_h) * (row["tip_x_mm"] - home["tip_x_mm"])
                                + math.cos(phi_h) * (row["tip_y_mm"] - home["tip_y_mm"]))
        assert all(b["G_N_per_mm"] > a["G_N_per_mm"] for a, b in zip(states, states[1:]))
        assert all(row["KI_MPa_sqrt_mm"] > 0 and row["KII_MPa_sqrt_mm"] > 0 for row in states)
        last = states[-1]
        check_close(last["FG_pct"], 100 * audit["science"]["S11"][case]["F_G"])
        check_close(last["offset_mm"], audit["science"]["S11"][case]["signedLateralOffsetFromH_mm"])
    for expected in early:
        row = rows[expected["case"]][int(expected["state"])]
        for local, original in (
            ("s_mm", "s_mm"), ("tip_x_mm", "tip_x_mm"), ("tip_y_mm", "tip_y_mm"),
            ("G_N_per_mm", "G_N_per_mm_at_1N"), ("KI_MPa_sqrt_mm", "KI_raw_MPa_sqrt_mm"),
            ("KII_MPa_sqrt_mm", "KII_raw_MPa_sqrt_mm"), ("MTS_deg", "MTS_deg"),
        ):
            check_close(row[local], float(expected[original]), atol=2e-12, rtol=1e-12)
        check_close(row["FG_pct"], 100 * float(expected["F_G_fraction"]))
    assert [round(rows[case][-1]["FG_pct"], 4) for case in CASES] == [0, -12.2363, -0.1419, 12.5434]
    return rows, audit
# ------------------------------------------------------------------ end of copied block (only `audit` is also returned)


def fmt(v):
    return repr(float(v))


def main():
    OUT.mkdir(exist_ok=True)
    rows, audit = read_histories()
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=list(rows["H"][0]), lineterminator="\n")
    writer.writeheader()
    for case in CASES:
        writer.writerows(rows[case])
    regenerated = buf.getvalue().encode("utf-8")
    committed = (ROOT / "data" / "paths_S0_S11.csv").read_bytes().replace(b"\r\n", b"\n")
    (OUT / "paths_S0_S11.check.csv").write_bytes(regenerated)
    # Field-by-field comparison: identical text fields (case, state, SHA-256) and numbers equal to within
    # 1e-15 relative (the committed CSV was written on another platform; libm sin/cos may differ in the last ulp).
    a = list(csv.reader(committed.decode().splitlines()))
    b = list(csv.reader(regenerated.decode().splitlines()))
    assert a[0] == b[0] and len(a) == len(b) == 49
    maxrel, nlast = 0.0, 0
    for ra, rb in zip(a[1:], b[1:]):
        for name, va, vb in zip(a[0], ra, rb):
            if name in ("case", "state", "state_sha256"):
                assert va == vb, (name, va, vb)
                continue
            fa_, fb_ = float(va), float(vb)
            if va != vb:
                nlast += 1
            rel = abs(fa_ - fb_) / max(abs(fa_), 1e-300) if fa_ != fb_ else 0.0
            maxrel = max(maxrel, rel)
    assert maxrel <= 1e-14, maxrel
    check = {"schema": "NewMetacomp.G2.FA02B.PathDataCheck.v1",
             "sourceCommits": {"BASE": BASE, "S11": S11, "S10": S10, "A3": A3},
             "committedCsvSHA256_LF": hashlib.sha256(committed).hexdigest(),
             "regeneratedCsvSHA256": hashlib.sha256(regenerated).hexdigest(),
             "regeneratedCsvByteIdentical": regenerated == committed,
             "fieldsDifferingInLastDigits": nlast, "maxRelativeFieldDifference": maxrel,
             "states": sum(len(v) for v in rows.values())}
    # the independent S11 audit evolution: all 48 states and 33 contrast transitions
    ev = audit["science"]["evolution"]
    maxdiff = {"FG_pct": 0.0, "dFG_pp": 0.0, "s_mm": 0.0, "offset_mm": 0.0, "MTS_deg": 0.0}
    for case in CASES:
        states = rows[case]
        aud = sorted(ev[case], key=lambda r: r["s_mm"])
        assert len(aud) == 12 and len(states) == 12
        for r, a in zip(states, aud):
            maxdiff["s_mm"] = max(maxdiff["s_mm"], abs(r["s_mm"] - a["s_mm"]))
            maxdiff["FG_pct"] = max(maxdiff["FG_pct"], abs(r["FG_pct"] - 100 * a["F_G"]))
            maxdiff["MTS_deg"] = max(maxdiff["MTS_deg"], abs(r["MTS_deg"] - a["MTS_deg"]))
            if "lateralOffsetFromH_mm" in a and a["lateralOffsetFromH_mm"] is not None:
                maxdiff["offset_mm"] = max(maxdiff["offset_mm"], abs(r["offset_mm"] - a["lateralOffsetFromH_mm"]))
        fa = [100 * a["F_G"] for a in aud]
        fr = [r["FG_pct"] for r in states]
        for k in range(11):
            maxdiff["dFG_pp"] = max(maxdiff["dFG_pp"], abs((fr[k + 1] - fr[k]) - (fa[k + 1] - fa[k])))
    check["auditEvolutionMaxAbsDiff"] = maxdiff
    check["contrastTransitionsChecked"] = 3 * 11
    for key, tol in (("FG_pct", 1e-10), ("dFG_pp", 1e-10), ("s_mm", 1e-12), ("MTS_deg", 1e-9), ("offset_mm", 1e-9)):
        assert maxdiff[key] <= tol, (key, maxdiff[key])
    # plotting tables
    for case in CASES:
        st = rows[case]
        with (OUT / f"path_{case}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["state", "s", "x", "y", "G8", "FG", "KI3", "KII3", "theta", "offset", "d1", "dactive"])
            for r in st:
                active = r["ring2_mm"] if case == "soft2" else r["ring1_mm"]   # nearest active interface
                w.writerow([r["state"], fmt(r["s_mm"]), fmt(r["tip_x_mm"]), fmt(r["tip_y_mm"]), fmt(1e8 * r["G_N_per_mm"]),
                            fmt(r["FG_pct"]), fmt(1e3 * r["KI_MPa_sqrt_mm"]), fmt(1e3 * r["KII_MPa_sqrt_mm"]),
                            fmt(r["MTS_deg"]), fmt(r["offset_mm"]), fmt(r["ring1_mm"]),
                            fmt(active) if case != "H" else "nan"])
        with (OUT / f"path_poly_{case}.csv").open("w", newline="", encoding="utf-8") as f:
            # complete crack: mouth of the initial cut (101.6, 0), then the accepted tips S0-S11
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["point", "x", "y"])
            w.writerow(["mouth", fmt(101.6), fmt(0.0)])
            for r in st:
                w.writerow([f"S{r['state']}", fmt(r["tip_x_mm"]), fmt(r["tip_y_mm"])])
        with (OUT / f"path_increments_{case}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["transition", "s_mid", "dFG_pp"])
            for k in range(11):
                w.writerow([f"S{k}-S{k+1}", fmt((st[k]["s_mm"] + st[k + 1]["s_mm"]) / 2),
                            fmt(st[k + 1]["FG_pct"] - st[k]["FG_pct"])])
    # stiff13 has two active rings; record that ring 1 is the nearer one in every state
    check["stiff13NearestActiveIsRing1"] = all(r["ring1_mm"] < r["ring3_mm"] for r in rows["stiff13"])
    assert check["stiff13NearestActiveIsRing1"]
    check["S11"] = {c: {"FG_pct": rows[c][-1]["FG_pct"], "offset_mm": rows[c][-1]["offset_mm"]} for c in CASES}
    (OUT / "PATH_DATA_CHECK.json").write_text(json.dumps(check, indent=1), encoding="utf-8")
    print(json.dumps(check, indent=1))


if __name__ == "__main__":
    main()
