"""발표 9장용 영문 그래프를 병합 기준 검정 결과표에서 생성한다."""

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
OUTPUT = ROOT / "presentation_charts" / "chart9_boeing_comparison_en.png"
ASSETS = {
    "BA": ("Boeing (BA)", "#eb6834", "#a83d15"),
    "AAPL": ("Apple (AAPL)", "#5c8bb9", "#234c78"),
    "SOXX": ("Semiconductor ETF (SOXX)", "#5c8bb9", "#234c78"),
    "SLX": ("Steel ETF (SLX)", "#16867b", "#11665e"),
    "SP500": ("S&P 500", "#8491a3", "#455367"),
}


def main() -> None:
    results = pd.read_csv(RESULTS)
    selection = results.loc[
        results["기준"].eq("병합")
        & results["비교"].eq("A_무역_순수부정_vs_무무역일")
        & results["윈도우"].eq("Day_T")
    ].set_index("자산")
    if not selection.index.is_unique:
        raise ValueError("검정 결과표에 같은 자산의 당일 비교가 중복되어 있습니다.")
    selection = selection.loc[list(ASSETS)]
    counts = selection[["N_이벤트", "N_대조"]].drop_duplicates()
    if len(counts) != 1:
        raise ValueError("선택한 자산의 당일 비교 표본 수가 일치하지 않습니다.")
    event_days, control_days = counts.iloc[0]

    system_font = {"Windows": "Malgun Gothic", "Darwin": "AppleGothic"}.get(platform.system())
    fonts = [system_font, "DejaVu Sans"] if system_font else ["DejaVu Sans"]
    plt.rcParams.update({"font.family": fonts, "axes.unicode_minus": False})
    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor="white")
    fig.subplots_adjust(left=0.25, right=0.965, bottom=0.205, top=0.81)
    fig.text(0.11, 0.93, "Boeing had the largest same-day gap among these assets",
             fontsize=21, fontweight="bold")
    fig.text(0.11, 0.866,
             f"{event_days:,} negative-only trade-tweet days vs. {control_days:,} days without trade tweets",
             fontsize=13, color="#414141")

    positions = range(len(selection))
    values = selection["차이"].tolist()
    labels, bar_colors, label_colors = zip(*ASSETS.values(), strict=True)
    ax.barh(positions, values, height=0.51, color=bar_colors, zorder=3)
    ax.set_xlim(min(-1.15, min(values) - 0.32), max(0.025, max(values) * 1.35))
    ax.set_yticks(list(positions), labels)
    ax.invert_yaxis()
    ax.axvline(0, color="#303030", linewidth=1.25, zorder=2)
    ax.grid(axis="x", color="#e3e3e3", linewidth=0.8, zorder=0)
    ax.xaxis.set_major_locator(MultipleLocator(0.25))
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:.2f}"))
    ax.set_xlabel("Difference in mean daily return (%p)", fontsize=12, labelpad=10)
    ax.tick_params(axis="both", length=0, labelsize=11, pad=10)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    ax.get_yticklabels()[0].set_fontweight("bold")

    for position, value, p_value, color in zip(positions, values, selection["p"], label_colors, strict=True):
        offset = -9 if value < 0 else 9
        alignment = "right" if value < 0 else "left"
        label = fmt_signed(value, p_value=p_value)
        ax.annotate(label, (value, position), xytext=(offset, 2),
                    textcoords="offset points", ha=alignment, va="bottom",
                    fontsize=17 if position == 0 else 14, fontweight="bold", color=color)
        ax.annotate(fmt_p(p_value, prefix="Welch p"), (value, position), xytext=(offset, -3),
                    textcoords="offset points", ha=alignment, va="top",
                    fontsize=10, color="#555555")

    fig.text(0.11, 0.044,
             f"{PCT_POINT_NOTE} P-values are unadjusted Welch tests vs. the control group. {STAR_NOTE}",
             fontsize=10, color="#555555")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"저장: {OUTPUT}")


if __name__ == "__main__":
    main()
