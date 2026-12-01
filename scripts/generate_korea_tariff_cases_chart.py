"""발표 12장에 제시된 두 관세 사건의 3거래일 누적 수익률을 그린다."""

import pandas as pd

from slide_chart_style import (
    CHROME,
    COLORS,
    KOREA_EVENTS_PATH,
    LABEL_COLORS,
    add_footnotes,
    add_header,
    annotate_vbar,
    create_slide_figure,
    save_slide_chart,
    style_slide_axes,
)

EVENTS = {
    "2018-03-01": "U.S. steel tariff announcement",
    "2019-05-06": "U.S. tariff hike threat on China",
}
ASSETS = {
    "S&P500_CAR3(%)": ("S&P 500", "slate_mid"),
    "KOSPI_CAR3(%)": ("KOSPI", "slate_dark"),
    "POSCO홀딩스_CAR3(%)": ("POSCO", "teal"),
    "삼성전자_CAR3(%)": ("Samsung\nElectronics", "secondary"),
    "현대차_CAR3(%)": ("Hyundai\nMotor", "slate_light"),
}
HIGHLIGHTS = ["POSCO홀딩스_CAR3(%)", "삼성전자_CAR3(%)"]


def main() -> None:
    events = pd.read_csv(KOREA_EVENTS_PATH).set_index("미국거래일_T")
    if not events.index.is_unique:
        raise ValueError("관세 사건 결과표에 미국 기준 거래일이 중복되어 있습니다.")
    events = events.loc[list(EVENTS)]
    returns = events[list(ASSETS)]

    fig, first, header_x = create_slide_figure("vbar", left=0.112, bottom=0.215, top=0.69)
    first.remove()
    left, right = fig.subplots(1, 2, sharey=True, gridspec_kw={"wspace": 0.14})
    add_header(fig, "Korean exporters in two tariff episodes",
               "Three-trading-day cumulative returns around each U.S. event", x=header_x)

    positions = range(len(ASSETS))
    labels, palettes = zip(*ASSETS.values(), strict=True)
    limits = (min(-7.4, returns.min().min() - 0.85), max(1.3, returns.max().max() + 0.85))
    for ax, (date, event), highlight in zip([left, right], EVENTS.items(), HIGHLIGHTS, strict=True):
        values = returns.loc[date].tolist()
        colors = [COLORS[key] for key in palettes]
        ax.bar(positions, values, color=colors, width=0.56, zorder=3)
        ax.set_ylim(*limits)
        ax.set_xticks(list(positions), labels)
        ax.set_title(event, loc="left", fontsize=13, fontweight="bold", pad=25)
        korea_date = events.loc[date, "한국_첫반응일_K"]
        ax.text(0, 1.033, f"U.S. session: {date}   |   Korea: {korea_date}", transform=ax.transAxes,
                fontsize=9.5, color=CHROME["muted"])
        style_slide_axes(ax, tick_step=2, tick_fmt="{x:.0f}", tick_pad=6)
        ax.tick_params(axis="x", labelsize=9.5)
        for x, value, key, palette in zip(positions, values, ASSETS, palettes, strict=True):
            annotate_vbar(ax, x, value, unit="%", decimals=1,
                          color=LABEL_COLORS[palette], focus=key == highlight)

    left.set_ylabel("3-day cumulative return (%)", fontsize=12, labelpad=12)
    add_footnotes(fig, [
        "U.S. returns start on the U.S. event day. Korean returns start on the first later Korean trading day.",
        "Two of the three case studies shown in the project. Returns are compounded and descriptive.",
    ], x=header_x)
    save_slide_chart(fig, "chart12_korea_tariff_cases_en.png")


if __name__ == "__main__":
    main()
