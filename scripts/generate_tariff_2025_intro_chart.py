"""발표 2장(도입 사례)용 2025년 4월 상호관세 발표 전후 자산 누적 수익률 경로 차트.

스토리보드 C1: S&P 500 · KOSPI · 삼성전자 · SK하이닉스 · 애플의 2025-04-02 종가 대비
누적 수익률을 거래일 경로로 그린다. 2025년 사례는 1기 분석 표본 밖의 동기 사례이므로
통계 검정은 하지 않고 단순 종가 수익률만 표시한다.

데이터: Yahoo Finance 종가(yfinance, auto_adjust=False). 최초 실행 시 내려받아
`data/tariff_2025_04_prices.csv`에 캐시하고, 이후에는 캐시를 읽는다 (`--refresh`로 재수신).
"""

from __future__ import annotations

import argparse
import sys

import pandas as pd

from slide_chart_style import (
    CHROME,
    COLORS,
    LABEL_COLORS,
    ROOT,
    add_footnotes,
    add_header,
    create_slide_figure,
    fmt_signed,
    save_slide_chart,
    style_slide_axes,
)

CACHE_PATH = ROOT / "data" / "tariff_2025_04_prices.csv"
OUTPUT_NAME = "chart2_tariff_2025_intro_en.png"

BASE_DATE = "2025-04-02"      # 상호관세 발표일 (미국 장 마감 후 발표) → 기준 종가
SHOCK_END_DATE = "2025-04-07"  # 발표 후 3거래일째 종가 (미국·한국 모두 4/3·4/4·4/7)
END_DATE = SHOCK_END_DATE      # 차트는 발표 후 3거래일 구간만 표시
DOWNLOAD_START, DOWNLOAD_END = "2025-03-31", "2025-04-15"

# 티커: (표시 이름, 색상 키, 마커, 선 굵기)
SERIES: dict[str, tuple[str, str, str, float]] = {
    "AAPL": ("Apple", "neg_line", "s", 2.2),
    "000660.KS": ("SK hynix", "secondary", "D", 2.2),
    "^GSPC": ("S&P 500", "navy", "o", 3.4),
    "005930.KS": ("Samsung", "teal", "^", 2.2),
    "^KS11": ("KOSPI", "slate_mid", "v", 2.2),
}

# 스토리보드 2장 수치와 일치해야 하는 3거래일 누적 수익률(%, 소수 첫째 자리)
EXPECTED_SHOCK = {"^GSPC": -10.7, "^KS11": -7.1, "005930.KS": -9.5, "000660.KS": -16.7, "AAPL": -19.0}


def load_prices(refresh: bool = False) -> pd.DataFrame:
    """캐시 CSV에서 종가를 읽거나, 없으면 yfinance로 내려받아 저장한다."""
    if CACHE_PATH.exists() and not refresh:
        prices = pd.read_csv(CACHE_PATH, index_col="Date", parse_dates=["Date"])
    else:
        import yfinance as yf

        raw = yf.download(
            list(SERIES), start=DOWNLOAD_START, end=DOWNLOAD_END, auto_adjust=False, progress=False
        )["Close"]
        prices = raw[list(SERIES)].copy()
        prices.index.name = "Date"
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        prices.to_csv(CACHE_PATH)
        print(f"Yahoo Finance 종가 저장: {CACHE_PATH}")

    missing = [t for t in SERIES if t not in prices.columns]
    if missing:
        raise ValueError(f"종가 데이터에 필요한 티커가 없습니다: {missing}")
    return prices[list(SERIES)]


def build_paths(prices: pd.DataFrame) -> pd.DataFrame:
    """기준일 종가 대비 누적 수익률(%) 경로를 계산한다. 경로 구간 내 결측은 허용하지 않는다."""
    window = prices.loc[BASE_DATE:END_DATE]
    if window.isna().any().any():
        nan_cells = window.isna().stack()
        raise ValueError(f"경로 구간에 결측 종가가 있습니다: {list(nan_cells[nan_cells].index)}")
    base = window.loc[pd.Timestamp(BASE_DATE)]
    return (window / base - 1) * 100


def main(refresh: bool = False) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    paths = build_paths(load_prices(refresh))
    shock = paths.loc[pd.Timestamp(SHOCK_END_DATE)]
    for ticker, expected in EXPECTED_SHOCK.items():
        if round(float(shock[ticker]), 1) != expected:
            raise ValueError(f"{ticker} 3거래일 누적 수익률이 스토리보드와 다릅니다: {shock[ticker]:.2f}% vs {expected}%")

    print("3거래일 누적 수익률 (4/2 종가 → 4/7 종가):")
    for ticker, (name, *_rest) in SERIES.items():
        print(f"  {name:<14} {shock[ticker]:+.2f}%")

    fig, ax, header_x = create_slide_figure("line_path", right=0.72, bottom=0.215)
    x = list(range(len(paths)))

    # 우측 라벨 Y 위치: 4/7 값 기준으로 정렬 후 최소 간격(%p)을 확보해 겹침 방지
    min_gap = 1.9
    label_y = shock.sort_values(ascending=False).copy()
    for i in range(1, len(label_y)):
        label_y.iloc[i] = min(label_y.iloc[i], label_y.iloc[i - 1] - min_gap)

    label_x = x[-1] + 0.12
    value_x = label_x + 1.05
    for ticker, (name, color_key, marker, lw) in SERIES.items():
        is_focus = ticker == "^GSPC"
        ax.plot(x, paths[ticker], color=COLORS[color_key], linewidth=lw, marker=marker,
                markersize=8 if is_focus else 6.5, zorder=4 if is_focus else 3,
                markeredgecolor="white", markeredgewidth=0.8)
        # 우측 라벨: 이름 + 3거래일 누적 수익률 (라벨을 옮긴 경우 점선 리더로 연결)
        y_lab = float(label_y[ticker])
        if abs(y_lab - float(shock[ticker])) > 0.05:
            ax.plot([x[-1] + 0.03, label_x - 0.02], [shock[ticker], y_lab],
                    color=COLORS[color_key], linewidth=0.9, linestyle=":", clip_on=False)
        ax.text(label_x, y_lab, name, ha="left", va="center", fontsize=13 if is_focus else 12,
                fontweight="bold", color=LABEL_COLORS[color_key], clip_on=False)
        ax.text(value_x, y_lab, fmt_signed(float(shock[ticker]), unit="", decimals=1) + "%",
                ha="right", va="center", fontsize=16 if is_focus else 13.5,
                fontweight="bold", color=LABEL_COLORS[color_key], clip_on=False)

    ax.text(value_x, 1.0, "3-day return", ha="right", va="center",
            fontsize=10, color=CHROME["muted"], clip_on=False)

    style_slide_axes(ax, grid_axis="y", zero_axis="y", tick_step=5, tick_fmt="{x:.0f}%")
    ax.set_xlim(-0.12, x[-1] + 0.06)
    ax.set_ylim(-21, 2)
    ax.set_xticks(x)
    ax.set_xticklabels(
        [f"Apr {d.day}\n" + ("(base)" if i == 0 else f"Day {i}") for i, d in enumerate(paths.index)],
        fontsize=11,
    )
    ax.set_ylabel("Cumulative return since Apr 2 close", fontsize=12, labelpad=10)

    add_header(
        fig,
        "One tariff announcement wiped 10.7% off the S&P 500 in three days",
        "April 2025 'reciprocal tariff' announcement (after US close, Apr 2) · daily closes, Apr 2 = 0%",
        x=header_x,
        title_size=20,
    )
    add_footnotes(
        fig,
        [
            "Source: Yahoo Finance daily closes. Announced after the US close on Apr 2 (KST Apr 3, early morning): Apr 3 is the first reaction day in both markets.",
            "Motivating case outside the 2017–2020 study sample; an official announcement, not a tweet. Not used as statistical evidence.",
        ],
        x=header_x,
    )
    save_slide_chart(fig, OUTPUT_NAME)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="2025년 4월 상호관세 도입 사례 차트 생성")
    parser.add_argument("--refresh", action="store_true", help="Yahoo Finance에서 종가를 다시 내려받는다")
    main(refresh=parser.parse_args().refresh)
