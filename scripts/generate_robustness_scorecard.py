"""발표 13장용 보잉·금리·위안화 강건성 비교표를 생성한다."""

import pandas as pd

from slide_chart_style import (
    CHROME,
    LABEL_COLORS,
    PLACEBO_PATH,
    REANALYSIS_COVID_PATH,
    REANALYSIS_ROBUSTNESS_PATH,
    STAR_NOTE,
    add_footnotes,
    fmt_p_cell,
    add_header,
    create_slide_figure,
    load_reanalysis_merged,
    save_slide_chart,
)

COMPARISON = "A_무역_순수부정_vs_무무역일"
ASSETS = [
    ("BA", "Day_T", "보잉 Day_T"),
    ("TNX", "Day_T", "10년물 금리 Day_T"),
    ("CNY", "CAR[0,+1]", "위안화 약세(USD/CNY) CAR[0,+1]"),
]
COVID_CHECKS = [
    "코로나제외_p",
    "2020제외_p",
    "변동성표준화_p",
    "변동성표준화_코로나제외_p",
    "순위검정_p",
]


def main() -> None:
    pairs = [(asset, window) for asset, window, _ in ASSETS]
    base = load_reanalysis_merged(comparison=COMPARISON).set_index(["자산", "윈도우"])
    monthly = pd.read_csv(REANALYSIS_ROBUSTNESS_PATH).query("기준 == '병합' and 비교 == @COMPARISON")
    monthly = monthly.set_index(["자산", "윈도우"])
    covid = pd.read_csv(REANALYSIS_COVID_PATH).query("비교 == @COMPARISON")
    covid = covid.set_index(["자산", "윈도우"])
    placebo = pd.read_csv(PLACEBO_PATH).query("방식 == '같은 달 안 무작위'").set_index("지표")
    if any(not data.index.is_unique for data in (base, monthly, covid, placebo)):
        raise ValueError("강건성 결과표에 같은 자산·구간 또는 위약 지표가 중복되어 있습니다.")

    counts = base.loc[pairs, ["N_이벤트", "N_대조"]]
    if not counts["N_이벤트"].eq(counts["N_이벤트"].iloc[0]).all() or counts["N_대조"].iloc[:2].nunique() != 1:
        raise ValueError("당일 자산 또는 이벤트군 간 비교 표본 수가 일치하지 않습니다.")

    bh = base.loc[pairs, "BH_보정_p"].tolist()
    month_p = monthly.loc[pairs, "월FE_p"].tolist()
    placebo_p = placebo.loc[[name for _, _, name in ASSETS], "경험적_p(가설방향)"].tolist()
    covid_p = covid.loc[pairs, COVID_CHECKS]
    covid_passed = covid_p.lt(0.05).sum(axis=1).tolist()
    family_size = len(base)

    rows = [
        (f"BH adjustment ({family_size} tests)\nAdjusted p, 10% FDR cutoff", [fmt_p_cell(p) for p in bh], [p <= .10 for p in bh]),
        ("Same-month comparison\nWelch p, 5% cutoff", [fmt_p_cell(p) for p in month_p], [p < .05 for p in month_p]),
        ("Within-month placebo\nOne-sided empirical p, 5% cutoff",
         [fmt_p_cell(p) for p in placebo_p], [p < .05 for p in placebo_p]),
        ("Pandemic sensitivity checks\nNumber with p < 0.05",
         [f"{n} / {len(COVID_CHECKS)}" for n in covid_passed], [n == len(COVID_CHECKS) for n in covid_passed]),
    ]

    fig, ax, header_x = create_slide_figure("vbar", left=0.124, bottom=0.18, top=0.8)
    add_header(fig, "Boeing and yields hold up in within-month checks",
               "Negative-only trade-tweet days versus days without trade tweets", x=header_x)
    ax.set_axis_off()
    table = ax.table(
        cellText=[[label, *values] for label, values, _ in rows],
        colLabels=["Robustness check", "Boeing\nEvent day", "10-year U.S. yield\nEvent day", "USD/CNY\n2-day cumulative"],
        colWidths=[0.40, 0.18, 0.21, 0.21], cellLoc="center", bbox=[0, 0, 1, 1],
    )
    table.auto_set_font_size(False)
    for (row, column), cell in table.get_celld().items():
        cell.set_edgecolor("white")
        cell.set_linewidth(2.4)
        label = cell.get_text()
        if row == 0:
            cell.set_facecolor("#e8edf3")
            label.set_fontsize(13)
            label.set_fontweight("bold")
        elif column == 0:
            cell.set_facecolor("#f0f3f6")
            label.set_fontsize(12)
        else:
            passed = rows[row - 1][2][column - 1]
            cell.set_facecolor("#e3f1ee" if passed else "#fce8df")
            label.set_color(LABEL_COLORS["teal"] if passed else LABEL_COLORS["neg_bar"])
            label.set_fontsize(19)
            label.set_fontweight("bold")
        if column == 0:
            label.set_ha("left")
            cell.PAD = 0.055

    event_days = counts["N_이벤트"].iloc[0]
    daily_controls, cumulative_controls = counts["N_대조"].iloc[[0, 2]]
    add_footnotes(fig, [
        f"Event days: {event_days:,}. Control days: {daily_controls:,} (event day), {cumulative_controls:,} (2-day).",
        "Teal: meets the row criterion. Orange: falls short. Yield tests use daily percentage changes.",
        f"Stars refer to the p-value shown in each cell: {STAR_NOTE}",
    ], x=header_x)
    save_slide_chart(fig, "chart13_robustness_scorecard_en.png")


if __name__ == "__main__":
    main()
