"""발표 7장용 영문 그래프를 병합 기준 검정 결과표에서 생성한다."""

import platform
from pathlib import Path

import matplotlib
import pandas as pd
from matplotlib.ticker import MultipleLocator, StrMethodFormatter

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from slide_chart_style import PCT_POINT_NOTE, STAR_NOTE, fmt_p, fmt_signed

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "reanalysis_2026-11-10" / "reanalysis_full.csv"
OUTPUT = ROOT / "presentation_charts" / "chart7_sp500_rebound_en.png"
WINDOWS = ["Day_T", "Day_T+1", "CAR[0,+1]", "CAR[0,+2]"]


def main() -> None:
    results = pd.read_csv(RESULTS)
    selection = results.loc[
        results["기준"].eq("병합")
        & results["비교"].eq("A_무역_순수부정_vs_무무역일")
        & results["자산"].eq("SP500")
    ].set_index("윈도우")
    if not selection.index.is_unique:
        raise ValueError("검정 결과표에 같은 S&P 500 윈도우가 중복되어 있습니다.")
    selection = selection.loc[WINDOWS]

    system_font = {"Windows": "Malgun Gothic", "Darwin": "AppleGothic"}.get(platform.system())
    fonts = [system_font, "DejaVu Sans"] if system_font else ["DejaVu Sans"]
    plt.rcParams.update({"font.family": fonts, "axes.unicode_minus": False})
    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor="white")
    fig.subplots_adjust(left=0.124, right=0.965, bottom=0.165, top=0.73)
    fig.text(0.124, 0.93, "S&P 500 returns around negative trade tweets",
             fontsize=23, fontweight="bold")
    fig.text(0.124, 0.866, "Negative-only days minus days without trade tweets",
             fontsize=13, color="#414141")

    positions = [0, 1, 2.55, 3.55]
    values = selection["차이"].tolist()
    bar_colors = ["#eb6834", "#2a78d6", "#183d68", "#abb8c8"]
    label_colors = ["#a83d15", "#1556a0", "#183d68", "#475569"]
    ax.bar(positions, values, width=0.53,
           color=bar_colors, zorder=3)
    ax.set_xlim(-0.58, 4.13)
    ax.set_ylim(min(-0.40, min(values) - 0.15), max(0.40, max(values) + 0.15))
    ax.axhline(0, color="#303030", linewidth=1.25, zorder=2)
    ax.axvline(1.775, color="#b9b9b9", linewidth=0.9, linestyle="--", zorder=1)
    ax.grid(axis="y", color="#e3e3e3", linewidth=0.8, zorder=0)
    ax.yaxis.set_major_locator(MultipleLocator(0.10))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:.2f}"))
    ax.set_ylabel("Mean return difference (%p)", fontsize=12, labelpad=12)
    ax.set_xticks(positions, ["Event day (T)", "Next trading day (T+1)",
                             "2-day cumulative", "3-day cumulative"])
    ax.tick_params(axis="both", length=0, labelsize=11, pad=9)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)

    for center, title in [(0.5, "Daily returns"), (3.05, "Cumulative returns")]:
        ax.text(center, 1.055, title, transform=ax.get_xaxis_transform(),
                ha="center", fontsize=13, fontweight="bold")

    for position, value, window, color in zip(positions, values, WINDOWS, label_colors, strict=True):
        p_value = float(selection.loc[window, "p"])
        focus = window == "CAR[0,+1]"
        direction = 1 if value >= 0 else -1
        vertical_alignment = "bottom" if value >= 0 else "top"
        ax.annotate(fmt_signed(value, p_value=p_value), (position, value), xytext=(0, 8 * direction),
                    textcoords="offset points", ha="center", va=vertical_alignment,
                    fontsize=18 if focus else 13, fontweight="bold", color=color, zorder=4)
        ax.annotate(fmt_p(p_value, prefix="Welch p"), (position, value),
                    xytext=(0, (31 if focus else 27) * direction),
                    textcoords="offset points", ha="center", va=vertical_alignment,
                    fontsize=10, color="#555555", zorder=4)

    fig.text(0.124, 0.050,
             f"{PCT_POINT_NOTE} Cumulative returns are compounded. "
             f"P-values are unadjusted Welch tests. {STAR_NOTE}",
             fontsize=10, color="#555555")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"저장: {OUTPUT}")


if __name__ == "__main__":
    main()
