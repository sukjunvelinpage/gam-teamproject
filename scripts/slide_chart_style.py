"""발표 슬라이드용 영문 차트(chart7~10 시리즈)의 공통 스타일·통계·저장 헬퍼 모듈.

기존 `scripts/generate_sp500_rebound_chart.py`, `scripts/generate_vix_noise_chart.py`,
`scripts/generate_boeing_comparison_chart.py`, `scripts/generate_treasury_yield_chart.py`에서
확립된 캔버스 규격(11×5.8 in, 300 DPI), 시맨틱 팔레트, 타이포그래피, 축 스타일 및
병합 기준 데이터/통계 함수를 재사용 가능하도록 캡슐화한다.
"""

from __future__ import annotations

import platform
import sys
from pathlib import Path

import matplotlib

if matplotlib.get_backend().lower() != "agg":
    matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import MultipleLocator, StrMethodFormatter
from scipy import stats

# ---------------------------------------------------------------------------
# 경로 상수 (레포지토리 루트 기준)
# ---------------------------------------------------------------------------
ROOT: Path = Path(__file__).resolve().parents[1]
DATA_PATH: Path = ROOT / "data" / "trump_market_analysis_input.csv"

REANALYSIS_DIR: Path = ROOT / "docs" / "reanalysis_2026-11-10"
REANALYSIS_FULL_PATH: Path = REANALYSIS_DIR / "reanalysis_full.csv"
REANALYSIS_ROBUSTNESS_PATH: Path = REANALYSIS_DIR / "reanalysis_robustness.csv"
REANALYSIS_COVID_PATH: Path = REANALYSIS_DIR / "reanalysis_covid.csv"
MULTIPLE_TESTING_PATH: Path = REANALYSIS_DIR / "multiple_testing_family.csv"
PLACEBO_PATH: Path = REANALYSIS_DIR / "placebo_test.csv"
MIXED_DAY_PATH: Path = REANALYSIS_DIR / "mixed_day_robustness.csv"

KOREA_DIR: Path = ROOT / "docs" / "korea_spillover_2026-11-11"
KOREA_FULL_PATH: Path = KOREA_DIR / "korea_full.csv"
KOREA_EVENTS_PATH: Path = KOREA_DIR / "korea_events.csv"
KOREA_ROBUSTNESS_PATH: Path = KOREA_DIR / "korea_robustness.csv"

OUTPUT_DIR: Path = ROOT / "presentation_charts"

# ---------------------------------------------------------------------------
# 디자인 토큰 상수 (chart7~10 기준)
# ---------------------------------------------------------------------------
FIGSIZE: tuple[float, float] = (11.0, 5.8)
DPI: int = 300
EXPECTED_TRADING_DAYS: int = 1007

COLORS: dict[str, str] = {
    "neg_bar": "#eb6834",      # 핵심 부정 충격 · 보잉 · 당일 하락 막대
    "neg_line": "#d75b2b",     # 신뢰구간 에러바 · 선 그래프용 고대비 주황
    "pos": "#2a78d6",          # 반등 · 긍정 · 연준 대조 계열
    "secondary": "#5c8bb9",    # 보조 노출 자산 막대 (애플 · 반도체 등)
    "navy": "#183d68",         # 핵심 누적 강조 (CAR[0,+1])
    "teal": "#16867b",         # 특수 대조/강조 (소음일 VIX · 철강 ETF · 위안화 등)
    "slate_dark": "#64748b",   # 통합/전체 기준선
    "slate_mid": "#8491a3",    # 벤치마크 비교 (S&P 500 등)
    "slate_light": "#abb8c8",  # 보조/배경 막대 · 선
}

LABEL_COLORS: dict[str, str] = {
    "neg_bar": "#a83d15",
    "neg_line": "#d75b2b",
    "pos": "#1556a0",
    "pos_line": "#2a78d6",
    "secondary": "#234c78",
    "navy": "#183d68",
    "teal": "#11665e",
    "slate_dark": "#475569",
    "slate_mid": "#455367",
    "slate_light": "#475569",
}

CHROME: dict[str, str] = {
    "bg": "white",
    "title": "#000000",
    "subtitle": "#414141",
    "muted": "#555555",
    "zero": "#303030",
    "divider": "#b9b9b9",
    "grid": "#e3e3e3",
}

LAYOUT_PRESETS: dict[str, dict[str, float]] = {
    "vbar_grouped": {"left": 0.124, "right": 0.965, "bottom": 0.165, "top": 0.73, "header_x": 0.124},
    "vbar": {"left": 0.124, "right": 0.965, "bottom": 0.23, "top": 0.80, "header_x": 0.124},
    "hbar": {"left": 0.25, "right": 0.965, "bottom": 0.205, "top": 0.81, "header_x": 0.11},
    "errorbar_wide": {"left": 0.39, "right": 0.955, "bottom": 0.24, "top": 0.80, "header_x": 0.085},
    "line_path": {"left": 0.11, "right": 0.83, "bottom": 0.20, "top": 0.79, "header_x": 0.11},
}


# ---------------------------------------------------------------------------
# Matplotlib 환경 설정 및 Figure/텍스트 레이아웃 헬퍼
# ---------------------------------------------------------------------------
def configure_matplotlib() -> list[str]:
    """Agg 백엔드, 크로스 플랫폼 폰트 폴백, 유니코드 마이너스 설정을 적용한다.

    반환값:
        적용된 font.family 우선순위 리스트.
    """
    if matplotlib.get_backend().lower() != "agg":
        matplotlib.use("Agg")
    system_font = {"Windows": "Malgun Gothic", "Darwin": "AppleGothic"}.get(platform.system())
    fonts = [system_font, "DejaVu Sans"] if system_font else ["NanumGothic", "DejaVu Sans"]
    plt.rcParams.update({"font.family": fonts, "axes.unicode_minus": False})
    return fonts


def create_slide_figure(layout: str = "vbar", **adjust_overrides: float) -> tuple[Figure, Axes, float]:
    """고정 슬라이드 규격(11×5.8 in)의 Figure와 Axes를 생성하고 여백 프리셋을 적용한다.

    매개변수:
        layout: `LAYOUT_PRESETS` 키 중 하나 (`vbar_grouped`, `vbar`, `hbar`,
            `errorbar_wide`, `line_path`).
        **adjust_overrides: `subplots_adjust` 인자(`left`, `right`, `bottom`, `top`)나
            `header_x`를 개별 덮어쓸 값.

    반환값:
        `(fig, ax, header_x)` 튜플.
    """
    if layout not in LAYOUT_PRESETS:
        available = ", ".join(LAYOUT_PRESETS)
        raise ValueError(f"알 수 없는 레이아웃 프리셋입니다: {layout!r} (사용 가능: {available})")

    configure_matplotlib()
    preset = dict(LAYOUT_PRESETS[layout])
    header_x = float(adjust_overrides.pop("header_x", preset.pop("header_x")))
    preset.update(adjust_overrides)

    fig, ax = plt.subplots(figsize=FIGSIZE, facecolor=CHROME["bg"])
    fig.subplots_adjust(**preset)
    return fig, ax, header_x


def add_header(
    fig: Figure,
    title: str,
    subtitle: str,
    *,
    x: float = 0.124,
    title_size: int = 22,
) -> None:
    """슬라이드 차트 상단의 굵은 제목과 부제를 표준 위치에 배치한다.

    매개변수:
        fig: 대상 Matplotlib Figure.
        title: 결론형 영문 제목(Action title).
        subtitle: 비교 대상·표본 설명 부제.
        x: 좌측 정렬 X 좌표 (일반적으로 `create_slide_figure`가 반환한 `header_x`).
        title_size: 제목 폰트 크기 (권장 21~23 pt).
    """
    fig.text(x, 0.93, title, fontsize=title_size, fontweight="bold", color=CHROME["title"])
    fig.text(x, 0.866, subtitle, fontsize=13, color=CHROME["subtitle"])


def add_footnotes(fig: Figure, lines: list[str], *, x: float = 0.124) -> None:
    """차트 하단 각주를 표준 행간으로 배치한다.

    매개변수:
        fig: 대상 Matplotlib Figure.
        lines: 위에서 아래 순서의 각주 문자열 리스트.
        x: 좌측 정렬 X 좌표.
    """
    if not lines:
        return
    if len(lines) == 1:
        y_positions = [0.044]
    elif len(lines) == 2:
        y_positions = [0.080, 0.040]
    else:
        y_positions = [0.036 + 0.036 * (len(lines) - 1 - idx) for idx in range(len(lines))]

    for y_pos, text in zip(y_positions, lines, strict=True):
        fig.text(x, y_pos, text, fontsize=10, color=CHROME["muted"])


def style_slide_axes(
    ax: Axes,
    *,
    grid_axis: str = "y",
    zero_axis: str | None = "y",
    tick_step: float | None = None,
    tick_fmt: str | None = None,
    tick_pad: int = 9,
) -> None:
    """4면 테두리 제거, 틱 스타일, 연한 격자선 및 0 기준선을 적용한다.

    매개변수:
        ax: 대상 Axes.
        grid_axis: 격자선을 그릴 축 (`"y"`, `"x"`, `"both"`, 또는 `"none"`).
        zero_axis: 0 기준선을 그릴 값 축 (`"y"`이면 수평선, `"x"`이면 수직선, `None`이면 생략).
        tick_step: 주 눈금 간격 (`MultipleLocator`).
        tick_fmt: 눈금 숫자 포맷 문자열 (예: `"{x:.2f}"`).
        tick_pad: 눈금 라벨 여백(pt).
    """
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    ax.tick_params(axis="both", length=0, labelsize=11, pad=tick_pad)

    if grid_axis in {"x", "y", "both"}:
        ax.grid(axis=grid_axis, color=CHROME["grid"], linewidth=0.8, zorder=0)

    if zero_axis == "y":
        ax.axhline(0, color=CHROME["zero"], linewidth=1.25, zorder=2)
    elif zero_axis == "x":
        ax.axvline(0, color=CHROME["zero"], linewidth=1.25, zorder=2)

    value_axis = ax.xaxis if (grid_axis == "x" or (grid_axis != "y" and zero_axis == "x")) else ax.yaxis
    if tick_step is not None:
        value_axis.set_major_locator(MultipleLocator(tick_step))
    if tick_fmt is not None:
        value_axis.set_major_formatter(StrMethodFormatter(tick_fmt))


# ---------------------------------------------------------------------------
# 수치 포맷팅 및 데이터 라벨 주석 헬퍼
# ---------------------------------------------------------------------------
# 유의수준 별표 기준 (AGENTS.md 통계 검정 표준: * p<0.1, ** p<0.05, *** p<0.01)
SIG_LEVELS: tuple[tuple[float, str], ...] = ((0.01, "***"), (0.05, "**"), (0.10, "*"))
PCT_POINT_NOTE: str = "%p = percentage points."
STAR_NOTE: str = "*** p < 0.01, ** p < 0.05, * p < 0.1."


def sig_stars(p_value: float | None) -> str:
    """p값에 해당하는 유의수준 별표 문자열을 반환한다 (유의하지 않으면 빈 문자열)."""
    if p_value is None or pd.isna(p_value):
        return ""
    for cutoff, stars in SIG_LEVELS:
        if p_value < cutoff:
            return stars
    return ""


def fmt_signed(
    value: float, unit: str = "%p", decimals: int = 2, p_value: float | None = None
) -> str:
    """부호를 포함한 수치를 생성하고 ASCII 하이픈을 유니코드 마이너스(−)로 치환한다.

    `%`·`%p` 단위는 숫자에 붙여 쓰고(`−0.79%p`), `bp` 등 그 외 단위는 한 칸 띄운다.
    `p_value`를 주면 유의수준 별표를 끝에 붙인다(`−0.79%p***`).
    """
    formatted = f"{value:+.{decimals}f}".replace("-", "\u2212")
    if unit:
        formatted += unit if unit.startswith("%") else f" {unit}"
    return formatted + sig_stars(p_value)


def fmt_p(p_value: float, prefix: str = "p", stars: bool = False) -> str:
    """p값을 소수점 셋째 자리까지 표준 형식으로 포맷한다 (0.001 미만은 `p < 0.001`)."""
    text = f"{prefix} < 0.001" if p_value < 0.001 else f"{prefix} = {p_value:.3f}"
    return text + (sig_stars(p_value) if stars else "")


def fmt_p_cell(p_value: float) -> str:
    """표 셀용 p값 표기 (`0.002***`, 0.001 미만은 `<0.001***`)."""
    text = "<0.001" if p_value < 0.001 else f"{p_value:.3f}"
    return text + sig_stars(p_value)


def annotate_vbar(
    ax: Axes,
    x: float,
    value: float,
    p_value: float | None = None,
    *,
    unit: str = "%p",
    decimals: int = 2,
    color: str = "#000000",
    focus: bool = False,
    p_prefix: str = "p",
) -> None:
    """세로 막대 끝 위(또는 아래)에 수치 라벨과 p값을 배치한다."""
    direction = 1 if value >= 0 else -1
    vertical_alignment = "bottom" if value >= 0 else "top"
    val_offset = (8 if focus else 7) * direction
    ax.annotate(
        fmt_signed(value, unit=unit, decimals=decimals, p_value=p_value),
        (x, value),
        xytext=(0, val_offset),
        textcoords="offset points",
        ha="center",
        va=vertical_alignment,
        fontsize=18 if focus else 14,
        fontweight="bold",
        color=color,
        zorder=4,
    )
    if p_value is not None:
        p_offset = (31 if focus else 29) * direction
        ax.annotate(
            fmt_p(p_value, prefix=p_prefix),
            (x, value),
            xytext=(0, p_offset),
            textcoords="offset points",
            ha="center",
            va=vertical_alignment,
            fontsize=10,
            color=CHROME["muted"],
            zorder=4,
        )


def annotate_hbar(
    ax: Axes,
    y: float,
    value: float,
    p_value: float | None = None,
    *,
    unit: str = "%p",
    decimals: int = 2,
    color: str = "#000000",
    focus: bool = False,
    p_prefix: str = "p",
) -> None:
    """가로 막대 끝 바깥쪽에 수치 라벨(상)과 p값(하)을 배치한다."""
    offset = -9 if value < 0 else 9
    alignment = "right" if value < 0 else "left"
    label = fmt_signed(value, unit=unit, decimals=decimals, p_value=p_value)

    if p_value is not None:
        ax.annotate(
            label,
            (value, y),
            xytext=(offset, 2),
            textcoords="offset points",
            ha=alignment,
            va="bottom",
            fontsize=17 if focus else 14,
            fontweight="bold",
            color=color,
            zorder=4,
        )
        ax.annotate(
            fmt_p(p_value, prefix=p_prefix),
            (value, y),
            xytext=(offset, -3),
            textcoords="offset points",
            ha=alignment,
            va="top",
            fontsize=10,
            color=CHROME["muted"],
            zorder=4,
        )
    else:
        ax.annotate(
            label,
            (value, y),
            xytext=(offset, 0),
            textcoords="offset points",
            ha=alignment,
            va="center",
            fontsize=17 if focus else 14,
            fontweight="bold",
            color=color,
            zorder=4,
        )


def annotate_ci_point(
    ax: Axes,
    x: float,
    y: float,
    value: float,
    p_value: float | None = None,
    *,
    unit: str = "bp",
    decimals: int = 2,
    color: str = "#000000",
    focus: bool = True,
    p_prefix: str = "p",
) -> None:
    """가로 신뢰구간 점 추정치 위쪽에 값, 아래쪽에 p값을 배치한다."""
    ax.annotate(
        fmt_signed(value, unit=unit, decimals=decimals, p_value=p_value),
        (x, y),
        xytext=(0, 12),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=17 if focus else 14,
        fontweight="bold",
        color=color,
        zorder=4,
    )
    if p_value is not None:
        ax.annotate(
            fmt_p(p_value, prefix=p_prefix),
            (x, y),
            xytext=(0, -13),
            textcoords="offset points",
            ha="center",
            va="top",
            fontsize=10,
            color=CHROME["muted"],
            zorder=4,
        )


def save_slide_chart(fig: Figure, output: str | Path) -> Path:
    """고정 크기(bbox_inches 미지정, 300 DPI, 흰 배경)로 PNG를 저장하고 닫는다.

    매개변수:
        fig: 저장할 Matplotlib Figure.
        output: 파일명(`str`이면 `OUTPUT_DIR` 아래에 저장) 또는 전체 `Path`.

    반환값:
        실제 저장된 파일의 `Path`.
    """
    path = OUTPUT_DIR / output if isinstance(output, str) else Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=DPI, facecolor=CHROME["bg"])
    plt.close(fig)
    print(f"저장: {path}")
    return path


# ---------------------------------------------------------------------------
# 데이터 로드 및 통계 검정 헬퍼
# ---------------------------------------------------------------------------
def load_reanalysis_merged(
    *,
    comparison: str | None = None,
    asset: str | None = None,
    window: str | None = None,
) -> pd.DataFrame:
    """`reanalysis_full.csv`에서 병합(`기준 == '병합'`) 결과만 필터링하여 반환한다."""
    results = pd.read_csv(REANALYSIS_FULL_PATH)
    mask = results["기준"].eq("병합")
    if comparison is not None:
        mask &= results["비교"].eq(comparison)
    if asset is not None:
        mask &= results["자산"].eq(asset)
    if window is not None:
        mask &= results["윈도우"].eq(window)
    return results.loc[mask].copy()


def load_market_data() -> pd.DataFrame:
    """일별 시장 입력 데이터를 날짜 오름차순으로 읽고 1,007 거래일 무결성을 검증한다."""
    market = pd.read_csv(DATA_PATH, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
    if len(market) != EXPECTED_TRADING_DAYS:
        raise ValueError(
            f"예상 거래일 수({EXPECTED_TRADING_DAYS})와 다릅니다: {len(market)}행 ({DATA_PATH})"
        )
    return market


def compute_windows(returns: pd.Series) -> dict[str, pd.Series]:
    """일별 수익률(소수 단위)에서 당일·익일·복리 누적초과수익률(%p 단위) 4개 윈도우를 계산한다.

    정의는 `scripts/reanalysis_merged_omissions.py` 및 `scripts/empirical_context_sentiment.py`와 동일하다.
    CAR[0,+k]는 k+1거래일 복리 누적수익률에서 전체 표본 평균을 뺀 값(%)이다.
    """
    r1 = returns.shift(-1)
    r2 = returns.shift(-2)
    c01 = (1 + returns) * (1 + r1) - 1
    c02 = (1 + returns) * (1 + r1) * (1 + r2) - 1
    return {
        "Day_T": returns * 100,
        "Day_T+1": r1 * 100,
        "CAR[0,+1]": (c01 - c01.mean()) * 100,
        "CAR[0,+2]": (c02 - c02.mean()) * 100,
    }


def welch_test(series: pd.Series, event: pd.Series, control: pd.Series) -> dict[str, float | int]:
    """이분산 Welch's t-test와 Welch–Satterthwaite 자유도 기반 95% 신뢰구간을 계산한다.

    수식:
        t = (mean_event - mean_ctrl) / sqrt(s_event^2 / n_event + s_ctrl^2 / n_ctrl)
        CI_95 = diff ± t_{0.975, dof} * SE

    매개변수:
        series: 검정 대상 일별 시계열.
        event: 이벤트일 불리언 마스크.
        control: 대조일 불리언 마스크.

    반환값:
        `{"diff", "p", "low", "high", "n", "n_ctrl"}` 딕셔너리.
    """
    x = series.loc[event].dropna()
    y = series.loc[control].dropna()
    if len(x) < 2 or len(y) < 2:
        raise ValueError(f"Welch t-검정을 위한 표본 수가 부족합니다: n_event={len(x)}, n_ctrl={len(y)}")

    p_value = float(stats.ttest_ind(x, y, equal_var=False).pvalue)
    var_x = float(x.var(ddof=1)) / len(x)
    var_y = float(y.var(ddof=1)) / len(y)
    se = float(np.sqrt(var_x + var_y))
    dof = (var_x + var_y) ** 2 / (var_x**2 / (len(x) - 1) + var_y**2 / (len(y) - 1))
    half = float(stats.t.ppf(0.975, dof)) * se
    diff = float(x.mean() - y.mean())
    return {
        "diff": diff,
        "p": p_value,
        "low": diff - half,
        "high": diff + half,
        "n": int(len(x)),
        "n_ctrl": int(len(y)),
    }


def _self_check() -> None:
    """파일 생성 없이 데이터 경로, 통계 계산, 포맷팅 일관성을 자체 검증한다."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    required_files = [
        DATA_PATH,
        REANALYSIS_FULL_PATH,
        REANALYSIS_ROBUSTNESS_PATH,
        REANALYSIS_COVID_PATH,
        MULTIPLE_TESTING_PATH,
        PLACEBO_PATH,
        MIXED_DAY_PATH,
        KOREA_FULL_PATH,
        KOREA_EVENTS_PATH,
        KOREA_ROBUSTNESS_PATH,
    ]
    missing = [str(p) for p in required_files if not p.exists()]
    if missing:
        raise FileNotFoundError(f"필수 데이터 파일이 없습니다: {missing}")

    market = load_market_data()
    # TNX_Close는 % 단위이므로 전일 대비 차분 * 100이 bp 변화량이다.
    yield_change_bp = market["TNX_Close"].diff() * 100
    neg_trade = market["Merged_Trade_Pure_Neg_Dummy"].eq(1)
    no_trade = market["Merged_Trade_Tweet_Dummy"].eq(0)
    fed = market["Fed_Tweet_Dummy"].eq(1)
    no_fed = market["Fed_Tweet_Dummy"].eq(0)

    trade_res = welch_test(yield_change_bp, neg_trade, no_trade)
    fed_res = welch_test(yield_change_bp, fed, no_fed)

    assert round(trade_res["diff"], 2) == -1.25 and round(trade_res["p"], 3) == 0.003
    assert trade_res["n"] == 123 and trade_res["n_ctrl"] == 655
    assert round(fed_res["diff"], 2) == -0.60 and round(fed_res["p"], 3) == 0.323
    assert fed_res["n"] == 111 and fed_res["n_ctrl"] == 895

    ba_row = load_reanalysis_merged(
        comparison="A_무역_순수부정_vs_무무역일", asset="BA", window="Day_T"
    ).iloc[0]
    cny_row = load_reanalysis_merged(
        comparison="A_무역_순수부정_vs_무무역일", asset="CNY", window="CAR[0,+1]"
    ).iloc[0]
    assert round(float(ba_row["차이"]), 3) == -0.786 and round(float(ba_row["p"]), 3) == 0.002
    assert round(float(cny_row["차이"]), 3) == 0.101 and round(float(cny_row["p"]), 3) == 0.009

    sp_car = compute_windows(market["SP500_Return"])["CAR[0,+1]"]
    sp_res = welch_test(sp_car, neg_trade, no_trade)
    sp_row = load_reanalysis_merged(
        comparison="A_무역_순수부정_vs_무무역일", asset="SP500", window="CAR[0,+1]"
    ).iloc[0]
    assert abs(sp_res["diff"] - float(sp_row["차이"])) < 1e-12
    assert abs(sp_res["p"] - float(sp_row["p"])) < 1e-12

    formatted_minus = fmt_signed(-0.252)
    assert formatted_minus == "\u22120.25%p", f"예상과 다른 포맷 결과: {formatted_minus!r}"
    assert sig_stars(0.002) == "***" and sig_stars(0.03) == "**" and sig_stars(0.07) == "*"
    assert sig_stars(0.10) == "" and fmt_signed(-0.786, p_value=0.002).endswith("0.79%p***")
    assert fmt_signed(-1.25, unit="bp").endswith("1.25 bp")

    print("[OK] 필수 CSV/데이터 파일 10종 존재 확인 (1,007 거래일)")
    print(
        f"[OK] TNX bp 변화 검증: 무역 순수부정 {fmt_signed(trade_res['diff'], 'bp')} "
        f"({fmt_p(trade_res['p'])}, n={trade_res['n']}/{trade_res['n_ctrl']}), "
        f"연준 {fmt_signed(fed_res['diff'], 'bp')} "
        f"({fmt_p(fed_res['p'])}, n={fed_res['n']}/{fed_res['n_ctrl']})"
    )
    print(
        f"[OK] reanalysis_full.csv 병합 기준 검증: "
        f"BA Day_T {ba_row['차이']:+.3f} (p={ba_row['p']:.3f}), "
        f"CNY CAR[0,+1] {cny_row['차이']:+.3f} (p={cny_row['p']:.3f})"
    )
    print(f"[OK] compute_windows / welch_test / fmt_signed 검증 완료: {formatted_minus}")


if __name__ == "__main__":
    _self_check()
