"""Read pinned Git evidence and draw the figures used in section 7.

Run from a clone with the four source commits available. Only this edition's
derived CSV and PDF artwork are written. Requires matplotlib and numpy.

FA02B: the report figures 12-16 are now drawn by scripts/figures (Build-Figures.ps1).
This script still writes data/paths_S0_S11.csv, but its matplotlib drawings go to
build/legacy_figures/ (ignored) so that they cannot overwrite the published figures.
"""
import csv
import json
import math
from pathlib import Path
import subprocess

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from matplotlib.ticker import FuncFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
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
COLORS = ("#32363c", "#25639e", "#00806e", "#b74532")
MARKS = ("o", "s", "D", "^")
STYLES = ("-", "--", "-.", ":")


def blob(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def load_json(commit, path):
    return json.loads(blob(commit, path))


def check_close(a, b, *, atol=1e-12, rtol=0):
    np.testing.assert_allclose(a, b, atol=atol, rtol=rtol)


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
    return rows


def figures(rows):
    plt.rcParams.update({"font.family": "Libertinus Serif", "font.size": 11,
                         "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})

    def columns(case, key):
        return np.array([row[key] for row in rows[case]])

    def plot(ax, case, x, y, *, label=None, markers=True):
        i = CASES.index(case)
        ax.plot(x, y, color=COLORS[i], linestyle=STYLES[i], linewidth=1.35,
                marker=MARKS[i] if markers else None, markersize=3.6, markerfacecolor="white",
                label=case if label is None else label)

    def axes(ax, ylabel, xlabel=None):
        ax.set(ylabel=ylabel)
        if xlabel:
            ax.set(xlabel=xlabel)
        ax.grid(alpha=.23, linewidth=.55)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _pos: f"{x:g}".replace(".", ",").replace("-", "−")))

    def save(fig, name):
        legacy = ROOT / "build" / "legacy_figures"
        legacy.mkdir(parents=True, exist_ok=True)
        fig.savefig(legacy / f"{name}.pdf", bbox_inches="tight", pad_inches=.08,
                    metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)

    fig = plt.figure(figsize=(6.65, 4.8), layout="constrained")
    top = fig.add_subplot(2, 1, 1)
    bottom = fig.add_subplot(2, 1, 2)
    top.add_patch(Rectangle((0, 0), 508, 203.2, fill=False, edgecolor="#5b636a", linewidth=.9))
    for ax in (top, bottom):
        for i, centre in enumerate(CENTRES, 1):
            ax.add_patch(Circle(centre, RING, facecolor="#edf0f3", edgecolor="#7b8289", linewidth=.65))
            ax.add_patch(Circle(centre, 6.35, facecolor="white", edgecolor="#676e75", linewidth=.65))
            ax.text(*centre, str(i), ha="center", va="center", fontsize=8, clip_on=True)
        for case in CASES:
            plot(ax, case, np.r_[101.6, columns(case, "tip_x_mm")], np.r_[0, columns(case, "tip_y_mm")],
                 markers=ax is bottom)
        ax.set_aspect("equal")
        axes(ax, "$y$, мм", "$x$, мм")
    top.set(xlim=(-4, 512), ylim=(-7, 231))
    bottom.set(xlim=(88, 173), ylim=(18, 89))
    top.plot([25.4, 482.6], [0, 0], linestyle="none", marker="^", color="#444a51", markersize=4)
    top.annotate("$P$", xy=(254, 202.5), xytext=(254, 231), ha="center",
                 arrowprops={"arrowstyle": "->", "color": "#444a51", "lw": .8})
    for ax, pos, text in ((top, (0.015, .90), "(а)"), (bottom, (.025, .90), "(б)")):
        ax.text(*pos, text, transform=ax.transAxes)
    bottom.legend(frameon=False, loc="center left", bbox_to_anchor=(1.02, .5))
    save(fig, "paths_S11")

    x = columns("H", "s_mm")
    fig, ax = plt.subplots(figsize=(6.35, 2.15), layout="constrained")
    for case in CASES:
        plot(ax, case, x, 1.e8 * columns(case, "G_N_per_mm"))
    axes(ax, "$G$, $10^{-8}$ Н/мм", "Довжина тріщини $s$, мм")
    ax.legend(frameon=False, loc="upper left", ncols=2)
    save(fig, "energy_S11")

    fig, axs = plt.subplots(2, 1, figsize=(6.35, 4.05), sharex=True, layout="constrained")
    for case in CASES:
        if case != "H":
            plot(axs[0], case, x, columns(case, "offset_mm"))
        plot(axs[1], case, x[1:], columns(case, "MTS_deg")[1:])
    axes(axs[0], "Бічне зміщення від H, мм")
    axes(axs[1], r"$\theta$, град", "Довжина тріщини $s$, мм")
    axs[0].axhline(0, color="#56606a", lw=.7)
    axs[1].legend(frameon=False, ncols=2, loc="upper left")
    save(fig, "offset_mts_S11")

    fig, axs = plt.subplots(2, 1, figsize=(6.35, 4.30), sharex=True, layout="constrained")
    for case in CASES:
        plot(axs[0], case, x, 1.e3 * columns(case, "KI_MPa_sqrt_mm"))
        plot(axs[1], case, x, 1.e3 * columns(case, "KII_MPa_sqrt_mm"))
    axes(axs[0], "$K_{\\mathrm{I}}$, $10^{-3}$ МПа$\\sqrt{\\mathrm{мм}}$")
    axes(axs[1], "$K_{\\mathrm{II}}$, $10^{-3}$ МПа$\\sqrt{\\mathrm{мм}}$", "Довжина тріщини $s$, мм")
    axs[0].legend(frameon=False, loc="upper left", ncols=2)
    axs[1].axhline(0, color="#56606a", lw=.7)
    save(fig, "sif_S11")

    fig, axs = plt.subplots(2, 1, figsize=(6.35, 4.0), sharex=True, layout="constrained")
    for case in CASES:
        plot(axs[0], case, x, columns(case, "ring1_mm"))
    for case in ("stiff13", "soft2", "soft1"):
        plot(axs[1], case, x, columns(case, "ring2_mm" if case == "soft2" else "ring1_mm"))
    axes(axs[0], "До контуру кільця 1, мм")
    axes(axs[1], "До активної межі, мм", "Довжина тріщини $s$, мм")
    axs[0].legend(frameon=False, ncols=2)
    axs[1].legend(frameon=False, ncols=3)
    save(fig, "distances_S11")


def main():
    histories = read_histories()
    with (ROOT / "data" / "paths_S0_S11.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(histories["H"][0]), lineterminator="\n")
        writer.writeheader()
        for case in CASES:
            writer.writerows(histories[case])
    figures(histories)


if __name__ == "__main__":
    main()
