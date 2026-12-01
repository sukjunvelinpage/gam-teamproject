"""발표 13장용 영문 강건성 점검표를 생성한다."""

import pandas as pd

from slide_chart_style import (
    CHROME,
    PLACEBO_PATH,
    REANALYSIS_COVID_PATH,
    REANALYSIS_ROBUSTNESS_PATH,
    STAR_NOTE,
    add_footnotes,
    fmt_p_cell,
    add_header,
    create_slide_figure,
    load_market_data,
    load_reanalysis_merged,
    save_slide_chart,
    welch_test,
)

COMPARISON = "A_무역_순수부정_vs_무무역일"
ASSETS = [
    ("BA", "Day_T", "보잉 Day_T"),
    ("TNX", "Day_T", "10년물 금리 Day_T"),
    ("CNY", "CAR[0,+1]", "위안화 약세(USD/CNY) CAR[0,+1]"),
    ("AAPL", "Day_T", "애플 Day_T"),
    ("SOXX", "Day_T", "반도체 ETF Day_T"),
]
COVID_CHECKS = [
    "코로나제외_p",
    "2020제외_p",
    "변동성표준화_p",
    "변동성표준화_코로나제외_p",
    "순위검정_p",
]
# 애플과 반도체 ETF는 같은 열에서 순서대로 표시한다.
COLUMNS = [(0,), (1,), (2,), (3, 4)]
CELL_COLORS = {
    "clear": ("#e3f1ee", "#11665e"),
    "weak": ("#fce8df", "#a83d15"),
    "mixed": ("#fef3d6", "#825016"),
    "neutral": ("#f1f3f6", "#455367"),
}


def significance_cells(p_values, cutoff, clear_label="Gap holds"):
    """각 열의 상태와 수치를 함께 표시한다."""
    cells = []
    for column in COLUMNS:
        values = [p_values[i] for i in column]
        passed = [value <= cutoff for value in values]
        if all(passed):
            label, status = clear_label, "clear"
        elif any(passed):
            label, status = "Mixed", "mixed"
        else:
            label, status = "Gap unclear", "weak"
        formatted = " / ".join(fmt_p_cell(value) for value in values)
        prefix = "p = " if len(values) == 1 else "p: "
        cells.append((f"{label}\n{prefix}{formatted}", status))
    return cells


def pandemic_cells(checks):
    """코로나 관련 점검 중 5% 기준을 충족한 횟수를 센다."""
    cells = []
    for column in COLUMNS:
        passed = [int(checks.iloc[i].lt(0.05).sum()) for i in column]
        total = len(COVID_CHECKS)
        status = "clear" if all(n == total for n in passed) else "mixed"
        if len(passed) == 1:
            caption = f"{passed[0]} of {total} checks"
        else:
            caption = f"{passed[0]} of {total} / {passed[1]} of {total}"
        cells.append((caption, status))
    return cells


def main() -> None:
    pairs = [(asset, window) for asset, window, _ in ASSETS]
    base = load_reanalysis_merged(comparison=COMPARISON).set_index(["자산", "윈도우"])
    monthly = pd.read_csv(REANALYSIS_ROBUSTNESS_PATH).query("기준 == '병합' and 비교 == @COMPARISON")
    monthly = monthly.set_index(["자산", "윈도우"])
    covid = pd.read_csv(REANALYSIS_COVID_PATH).query("비교 == @COMPARISON").set_index(["자산", "윈도우"])
    placebo = pd.read_csv(PLACEBO_PATH).query("방식 == '같은 달 안 무작위'").set_index("지표")
    if any(not frame.index.is_unique for frame in (base, monthly, covid, placebo)):
        raise ValueError("강건성 표에 중복된 자산·구간 또는 위약 지표가 있습니다.")

    counts = base.loc[pairs, ["N_이벤트", "N_대조"]].reset_index()
    daily_controls = counts.loc[counts["윈도우"].eq("Day_T"), "N_대조"]
    if counts["N_이벤트"].nunique() != 1 or daily_controls.nunique() != 1:
        raise ValueError("같은 구간에서 자산별 비교 표본 수가 일치하지 않습니다.")

    market = load_market_data()
    event = market["Merged_Trade_Pure_Neg_Dummy"].eq(1)
    control = market["Merged_Trade_Tweet_Dummy"].eq(0)
    # 본 결과의 누적 기간과 무관하게 모든 지표에서 사건 직전 하루만 비교한다.
    pre_event_p = [
        welch_test(market[f"{ticker}_Return"].shift(1) * 100, event, control)["p"]
        for ticker, _ in pairs
    ]
    pre_event = []
    for column in COLUMNS:
        values = [pre_event_p[index] for index in column]
        detected = [value < 0.05 for value in values]
        if all(detected):
            label, status = "Gap detected", "weak"
        elif any(detected):
            label, status = "Mixed", "mixed"
        else:
            label, status = "No clear gap", "neutral"
        prefix = "p = " if len(values) == 1 else "p: "
        formatted = " / ".join(fmt_p_cell(value) for value in values)
        pre_event.append((f"{label}\n{prefix}{formatted}", status))

    rows = [
        ("Was it just a weak month?\nSubtract each month's average",
         significance_cells(monthly.loc[pairs, "월FE_p"].tolist(), 0.05)),
        ("Could random days look similar?\nShuffle dates within each month",
         significance_cells(placebo.loc[[name for _, _, name in ASSETS], "경험적_p(가설방향)"].tolist(),
                            0.05, clear_label="Gap stands out")),
        ("Did testing many outcomes matter?\nAdjust for all tests (BH)",
         significance_cells(base.loc[pairs, "BH_보정_p"].tolist(), 0.10, clear_label="Meets cutoff")),
        ("Did the pandemic drive the result?\nRepeat five sensitivity checks",
         pandemic_cells(covid.loc[pairs, COVID_CHECKS])),
        ("Was there already a gap?\nCompare the previous trading day", pre_event),
    ]

    fig, ax, header_x = create_slide_figure(
        "vbar", left=0.066, right=0.974, bottom=0.16, top=0.8, header_x=0.066
    )
    add_header(fig, "Boeing and 10-year yields held up in same-month checks",
               "Negative-only trade-tweet days compared with days without trade tweets", x=header_x)
    ax.set_axis_off()
    table = ax.table(
        cellText=[[question, *[text for text, _ in cells]] for question, cells in rows],
        colLabels=["Question we checked", "Boeing\nSame day", "10-year U.S. yield\nSame day",
                   "Yuan (USD/CNY)\n2-day cumulative", "Apple / chip ETF\nSame day"],
        colWidths=[0.33, 0.155, 0.18, 0.165, 0.17], cellLoc="center", bbox=[0, 0, 1, 1],
    )
    table.auto_set_font_size(False)
    for (row, column), cell in table.get_celld().items():
        cell.set_edgecolor("white")
        cell.set_linewidth(2)
        label = cell.get_text()
        label.set_color(CHROME["title"])
        if row == 0 or column == 0:
            cell.set_facecolor("#e8edf3" if row == 0 or row in (1, 2) else "#f1f3f6")
            label.set_fontsize(11 if row == 0 else 10.75)
            label.set_fontweight("bold" if row in (0, 1, 2) else "normal")
        else:
            status = rows[row - 1][1][column - 1][1]
            bg, fg = CELL_COLORS[status]
            cell.set_facecolor(bg)
            label.set_color(fg)
            # 두 자산의 p값과 별표를 함께 표시하는 마지막 열은 셀 폭에 맞게 글자를 줄인다.
            label.set_fontsize(10.25 if column == len(COLUMNS) else 11.25)
            label.set_fontweight("bold")
        if column == 0:
            label.set_ha("left")
            cell.PAD = 0.05

    cumulative_controls = counts.loc[counts["윈도우"].eq("CAR[0,+1]"), "N_대조"].iloc[0]
    add_footnotes(fig, [
        f"BH row: adjusted p from {len(base)} tests, 10% cutoff. Other outcome checks use 5%. Yield tests use daily percentage changes.",
        f"Event days: {counts['N_이벤트'].iloc[0]:,}. Control days: {daily_controls.iloc[0]:,} for daily results, {cumulative_controls:,} for 2-day results.",
        f"Stars refer to the p-value shown in each cell: {STAR_NOTE}",
    ], x=header_x)
    save_slide_chart(fig, "chart13_robustness_matrix_en.png")


if __name__ == "__main__":
    main()
