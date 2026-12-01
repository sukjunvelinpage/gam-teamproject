"""발표 8장용 영문 VIX 그래프를 병합 기준 검정 결과표에서 생성한다."""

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
OUTPUT = ROOT / "presentation_charts" / "chart8_vix_noise_en.png"
COMPARISONS = [
    "A_무역_통합_vs_무무역일",
    "A_무역_순수부정_vs_무무역일",
    "A_무역_소음만_vs_무무역일",
]


def main() -> None:
    results = pd.read_csv(RESULTS)
    selection = results.loc[
        results["기준"].eq("병합")
        & results["자산"].eq("VIX")
        & results["윈도우"].eq("Day_T")
    ].set_index("비교")
    if not selection.index.is_unique:
        raise ValueError("검정 결과표에 같은 VIX 당일 비교가 중복되어 있습니다.")
    selection = selection.loc[COMPARISONS]

    system_font = {"Windows": "Malgun Gothic", "Darwin": "AppleGothic"}.get(platform.system())
    fonts = [system_font, "DejaVu Sans"] if system_font else ["DejaVu Sans"]
    plt.rcParams.update({"font.family": fonts, "axes.unicode_minus": False})
    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor="white")
    fig.subplots_adjust(left=0.124, right=0.965, bottom=0.23, top=0.80)
    fig.text(0.124, 0.93, "VIX also rose on noise-only days",
             fontsize=23, fontweight="bold")
    fig.text(0.124, 0.866, "Event-day VIX change relative to days without trade tweets",
             fontsize=13, color="#414141")

    positions = range(len(selection))
    values = selection["차이"].tolist()
    bar_colors = ["#64748b", "#eb6834", "#16867b"]
    label_colors = ["#475569", "#a83d15", "#11665e"]
    ax.bar(positions, values, width=0.49, color=bar_colors, zorder=3)
    ax.set_xlim(-0.53, 2.53)
    ax.set_ylim(min(0, min(values) * 1.27), max(3.6, max(values) + 0.75))
    ax.axhline(0, color="#303030", linewidth=1.25, zorder=2)
    ax.grid(axis="y", color="#e3e3e3", linewidth=0.8, zorder=0)
    ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:.0f}"))
    ax.set_ylabel("Difference in mean VIX change (%p)", fontsize=12, labelpad=12)
    groups = ["All trade-tweet days", "Negative-only days", "Noise-only days"]
    ax.set_xticks(positions, [
        f"{label}\n(n = {count:,})"
        for label, count in zip(groups, selection["N_이벤트"], strict=True)
    ])
    ax.tick_params(axis="both", length=0, labelsize=11, pad=9)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)

    p_values = selection["p"].tolist()
    for position, value, p_value, color in zip(positions, values, p_values, label_colors, strict=True):
        focus = position == 2
        direction = 1 if value >= 0 else -1
        vertical_alignment = "bottom" if value >= 0 else "top"
        ax.annotate(fmt_signed(value, p_value=p_value), (position, value), xytext=(0, 7 * direction),
                    textcoords="offset points", ha="center", va=vertical_alignment,
                    fontsize=18 if focus else 14, fontweight="bold", color=color)
        ax.annotate(fmt_p(p_value, prefix="Welch p"), (position, value), xytext=(0, 29 * direction),
                    textcoords="offset points", ha="center", va=vertical_alignment,
                    fontsize=10, color="#555555")

    control_days = selection["N_대조"].unique()
    if len(control_days) != 1:
        raise ValueError("세 비교의 VIX 당일 대조군 표본 수가 일치하지 않습니다.")
    fig.text(0.124, 0.077, f"Control: {control_days[0]:,} days without trade tweets.",
             fontsize=10, color="#555555")
    fig.text(0.124, 0.038, f"{PCT_POINT_NOTE} P-values are unadjusted Welch tests. {STAR_NOTE}",
             fontsize=10, color="#555555")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"저장: {OUTPUT}")


if __name__ == "__main__":
    main()
