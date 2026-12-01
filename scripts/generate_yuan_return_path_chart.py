"""발표 11장용 위안화·미국 주식 누적 경로를 병합 기준으로 그린다."""

from slide_chart_style import (
    CHROME,
    COLORS,
    LABEL_COLORS,
    PCT_POINT_NOTE,
    STAR_NOTE,
    add_footnotes,
    add_header,
    create_slide_figure,
    fmt_p,
    fmt_signed,
    load_reanalysis_merged,
    save_slide_chart,
    style_slide_axes,
)

COMPARISON = "A_무역_순수부정_vs_무무역일"
WINDOWS = ["Day_T", "CAR[0,+1]", "CAR[0,+2]"]
SERIES = {
    "SP500": ("S&P 500", "slate_mid", "^", "-."),
    "AAPL": ("Apple", "secondary", "s", "--"),
    "BA": ("Boeing", "neg_line", "D", "-"),
    "CNY": ("USD/CNY", "teal", "o", "-"),
}


def main() -> None:
    results = load_reanalysis_merged(comparison=COMPARISON)
    selected = results.loc[
        results["자산"].isin(SERIES) & results["윈도우"].isin(WINDOWS)
    ].set_index(["자산", "윈도우"])
    if not selected.index.is_unique:
        raise ValueError("검정 결과표에 같은 자산의 누적 구간이 중복되어 있습니다.")

    paths = selected["차이"].unstack("윈도우").loc[list(SERIES), WINDOWS]
    counts = selected[["N_이벤트", "N_대조"]].unstack("윈도우")
    if not counts.nunique().eq(1).all():
        raise ValueError("같은 구간에서 자산별 비교 표본 수가 일치하지 않습니다.")
    event_counts = counts["N_이벤트"].loc["CNY", WINDOWS].tolist()
    control_counts = counts["N_대조"].loc["CNY", WINDOWS].tolist()

    fig, ax, header_x = create_slide_figure("line_path", right=0.73, bottom=0.25)
    add_header(fig, "Yuan weakness built over three trading days",
               "Negative-only trade-tweet days minus days without trade tweets", x=header_x)
    positions = [0, 1, 2]
    lines = {}
    for asset, (label, palette, marker, linestyle) in SERIES.items():
        highlight = asset == "CNY"
        lines[asset], = ax.plot(
            positions, paths.loc[asset], label=label, color=COLORS[palette],
            marker=marker, linestyle=linestyle, linewidth=3 if highlight else 2,
            markersize=7 if highlight else 6, zorder=4 if highlight else 3,
        )

    ax.set_xlim(-0.22, 2.16)
    ax.set_ylim(min(-0.90, paths.min().min() - 0.08), max(0.40, paths.max().max() + 0.13))
    ax.set_xticks(positions, ["Event day (T)", "2-day cumulative", "3-day cumulative"])
    ax.set_ylabel("Mean return difference (%p)", fontsize=12, labelpad=12)
    style_slide_axes(ax, tick_step=0.25, tick_fmt="{x:.2f}")
    fig.legend([lines[asset] for asset in ["CNY", "BA", "AAPL", "SP500"]],
               ["USD/CNY", "Boeing", "Apple", "S&P 500"],
               loc="lower left", bbox_to_anchor=(header_x, 0.116),
               ncol=4, frameon=False, fontsize=11)

    for position, window in zip(positions[:2], WINDOWS[:2], strict=True):
        level = paths.loc["CNY", window]
        p_value = float(selected.loc[("CNY", window), "p"])
        ax.annotate(fmt_signed(level, p_value=p_value), (position, level), xytext=(0, 24),
                    textcoords="offset points", ha="center", va="bottom",
                    fontsize=13, fontweight="bold", color=LABEL_COLORS["teal"], zorder=5)
        ax.annotate(fmt_p(p_value), (position, level), xytext=(0, 10),
                    textcoords="offset points", ha="center", va="bottom",
                    fontsize=10, color=CHROME["muted"], zorder=5)

    final = selected.loc[("CNY", WINDOWS[-1])]
    fig.text(0.765, 0.69, "USD/CNY", color=LABEL_COLORS["teal"], fontsize=16, fontweight="bold")
    fig.text(0.765, 0.63, "3-day cumulative gap", fontsize=12)
    fig.text(0.765, 0.51, fmt_signed(final["차이"], p_value=final["p"]), color=LABEL_COLORS["teal"],
             fontsize=27, fontweight="bold")
    fig.text(0.765, 0.45, fmt_p(final["p"], prefix="Welch p"), fontsize=11, color=CHROME["muted"])
    windows_n = " / ".join(str(n) for n in control_counts)
    event_n = " / ".join(str(n) for n in event_counts) if len(set(event_counts)) > 1 else str(event_counts[0])
    add_footnotes(fig, [
        f"Event days: {event_n}. Control days by window: {windows_n}. "
        f"P-values (USD/CNY) are unadjusted Welch tests. {STAR_NOTE}",
        f"{PCT_POINT_NOTE} Cumulative returns are compounded. Higher USD/CNY means a weaker yuan.",
    ], x=header_x)
    save_slide_chart(fig, "chart11_yuan_return_path_en.png")


if __name__ == "__main__":
    main()
