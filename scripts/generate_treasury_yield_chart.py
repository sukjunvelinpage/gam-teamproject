"""발표 10장용 영문 그래프를 일별 금리 수준에서 생성한다."""

import platform
from pathlib import Path

import matplotlib
import pandas as pd
from matplotlib.ticker import MultipleLocator, StrMethodFormatter

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from generate_presentation_charts import welch
from slide_chart_style import STAR_NOTE, fmt_p, fmt_signed

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "trump_market_analysis_input.csv"
OUTPUT = ROOT / "presentation_charts" / "chart10_treasury_yield_en.png"


def main() -> None:
    market = pd.read_csv(DATA, parse_dates=["Date"]).sort_values("Date")
    # TNX_Close는 이미 % 단위다. 금리 수준의 전일 대비 차이 0.01%p는 1bp다.
    yield_change_bp = market["TNX_Close"].diff() * 100
    negative_trade = market["Merged_Trade_Pure_Neg_Dummy"].eq(1)
    no_trade = market["Merged_Trade_Tweet_Dummy"].eq(0)
    trade_result = welch(yield_change_bp, negative_trade, no_trade)
    means = [yield_change_bp[negative_trade].mean(), yield_change_bp[no_trade].mean()]
    labels = [
        f"Negative-only trade-tweet days\n(n = {trade_result['n']:,})",
        f"Days without trade tweets\n(n = {trade_result['n_ctrl']:,})",
    ]

    system_font = {"Windows": "Malgun Gothic", "Darwin": "AppleGothic"}.get(platform.system())
    fonts = [system_font, "DejaVu Sans"] if system_font else ["DejaVu Sans"]
    plt.rcParams.update({"font.family": fonts, "axes.unicode_minus": False})
    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor="white")
    fig.subplots_adjust(left=0.12, right=0.67, bottom=0.24, top=0.79)
    fig.text(0.12, 0.93, "Same-day change in the U.S. 10-year Treasury yield",
             fontsize=22, fontweight="bold")
    fig.text(0.12, 0.866, "The same trade-tweet groups as in the stock-return analysis",
             fontsize=13, color="#414141")

    positions = [0, 1]
    ax.bar(positions, means, width=0.47, color=["#eb6834", "#8491a3"], zorder=3)
    ax.set_xlim(-0.55, 1.55)
    ax.set_ylim(min(-1.55, min(means) - 0.3), max(0.35, max(means) + 0.3))
    ax.set_xticks(positions, labels)
    ax.axhline(0, color="#303030", linewidth=1.25, zorder=2)
    ax.grid(axis="y", color="#e3e3e3", linewidth=0.8, zorder=0)
    ax.yaxis.set_major_locator(MultipleLocator(0.5))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:.1f}"))
    ax.set_ylabel("Mean daily yield change (bp)", fontsize=12, labelpad=10)
    ax.tick_params(axis="both", length=0, labelsize=11, pad=9)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)

    for position, value, color in zip(positions, means, ["#a83d15", "#455367"], strict=True):
        label = f"{value:+.2f} bp".replace("-", "−")
        ax.annotate(label, (position, value), xytext=(0, 8 if value >= 0 else -8),
                    textcoords="offset points", ha="center", va="bottom" if value >= 0 else "top",
                    fontsize=15, fontweight="bold", color=color)

    diff_label = fmt_signed(trade_result["diff"], unit="bp", p_value=trade_result["p"])
    fig.text(0.73, 0.64, "Difference in means", fontsize=13, fontweight="bold")
    fig.text(0.73, 0.51, diff_label, fontsize=31, fontweight="bold", color="#a83d15")
    fig.text(0.73, 0.43, fmt_p(trade_result["p"], prefix="Welch p"), fontsize=12, color="#555555")
    fig.text(0.12, 0.048, f"1 bp = 0.01%p. The p-value is an unadjusted Welch test. {STAR_NOTE}",
             fontsize=10, color="#555555")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"저장: {OUTPUT}")


if __name__ == "__main__":
    main()
