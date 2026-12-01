# 발표 슬라이드 영문 차트 표준 (`chart7`~`chart10` 시리즈 기준)

> 본 규칙은 2026-11-24 확립된 발표 슬라이드용 영문 차트(`presentation_charts/chart*_en.png`)와 공용 헬퍼 모듈(`scripts/slide_chart_style.py`)의 디자인·통계·코드 작성 표준입니다.

---

## 1. 현행 표준 vs 레거시 스크립트 구분

| 구분 | 대상 스크립트 / 출력 | 용도 및 취급 |
| :--- | :--- | :--- |
| **현행 슬라이드 표준** | `scripts/slide_chart_style.py`<br>`scripts/generate_*_chart.py` (`chart7`~`chart10`) | 향후 신규 슬라이드 차트(`chart11+` 및 초기 슬라이드)가 **반드시 따라야 할 기준** |
| **레거시 v1 (참고 전용)** | `scripts/generate_presentation_charts.py` (`chart1~4`)<br>`scripts/korea_spillover_analysis.py` (`chart5`) | 이전 12장 구성/국문 다중패널 기준. **신규 슬라이드 스타일로 복제 금지** (`welch` 등 통계 검증 비교용으로만 참고) |
| **수식 렌더링 전용** | `scripts/render_equations.py` (`equations/*.png`) | 보고서·슬라이드 삽입용 LaTeX 수식 이미지 생성 전용 |

> [!NOTE]
> `.agents/rules/02_python_code_standards.md`의 일반 규칙(`bbox_inches='tight'`, 국문 라벨)과 달리, **현행 PPT 슬라이드 영문 차트**는 슬라이드 내 이미지 배율·위치를 고정하기 위해 **고정 캔버스 `11×5.8 in` + `subplots_adjust` + `bbox_inches` 미지정(`3300×1740 px`)**, **영문 라벨**, **비보정 Welch `p = 0.xxx` 표기 + 유의수준 별표(`*`) 병기**(2.5절)를 사용합니다.

---

## 2. 시각 디자인 스펙

### 2.1 캔버스 및 여백 프리셋 (`LAYOUT_PRESETS`)
- **크기 / 해상도:** `figsize=(11.0, 5.8)`, `dpi=300`, `facecolor="white"` (`3300×1740 px` 고정).
- **`bbox_inches="tight"` 사용 금지:** 저장 시 `fig.savefig(path, dpi=300, facecolor="white")`를 사용하여 모든 슬라이드 차트의 픽셀 치수와 제목 Y좌표를 동일하게 유지합니다.
- **레이아웃 프리셋 (`scripts/slide_chart_style.py` 내 `create_slide_figure`):**

| 프리셋 키 | 차트 유형 | `left` | `right` | `bottom` | `top` | `header_x` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `vbar_grouped` | 그룹 세로 막대 (예: `chart7`) | 0.124 | 0.965 | 0.165 | 0.73 | 0.124 |
| `vbar` | 기본 세로 막대 (예: `chart8`) | 0.124 | 0.965 | 0.230 | 0.80 | 0.124 |
| `hbar` | 가로 막대 (예: `chart9`) | 0.250 | 0.965 | 0.205 | 0.81 | 0.110 |
| `errorbar_wide` | 긴 Y축 라벨 에러바 (예: `chart10`) | 0.390 | 0.955 | 0.240 | 0.80 | 0.085 |
| `line_path` | 다중 경로 선 그래프 (예: 11장 시차 경로) | 0.110 | 0.830 | 0.200 | 0.79 | 0.110 |

### 2.2 타이포그래피 계층
- **폰트 패밀리:** Windows `Malgun Gothic` / macOS `AppleGothic` / 기타 `NanumGothic` + `DejaVu Sans` 폴백 (`axes.unicode_minus=False`).
- **제목 (Action title):** `y=0.93`, `fontsize=21~23`, `fontweight="bold"`, `#000000` (결론형 한 문장).
- **부제:** `y=0.866`, `fontsize=13`, `#414141` (비교 그룹·표본 수 명시).
- **패널/그룹 소제목:** `fontsize=13`, `fontweight="bold"`.
- **축 제목:** `fontsize=12`, `labelpad=10~12`.
- **축 눈금 / 범주 라벨:** `fontsize=11`, `pad=9~10`, `tick length=0`.
- **데이터 수치 라벨:** 강조 항목 `fontsize=17~18` bold, 일반 항목 `fontsize=13~14` bold.
- **p값 및 하단 각주:** `fontsize=10`, `#555555` (p값 바로 위 수치 라벨에 유의성 별표 병기, 2.5절).

### 2.3 시맨틱 색상 팔레트 (`COLORS` & `LABEL_COLORS`)

| 역할 | 키 (`COLORS`) | 채움색 (Hex) | 라벨 텍스트색 (`LABEL_COLORS`) |
| :--- | :--- | :--- | :--- |
| 핵심 부정 충격 · 보잉 · 당일 하락 | `neg_bar` | `#eb6834` | `#a83d15` |
| 신뢰구간 에러바 · 부정 경로 선 | `neg_line` | `#d75b2b` | `#d75b2b` |
| 반등 · 긍정 · 연준 대조 | `pos` | `#2a78d6` | `#1556a0` (`pos_line`: `#2a78d6`) |
| 보조 노출 자산 (애플 · 반도체 등) | `secondary` | `#5c8bb9` | `#234c78` |
| 핵심 누적 강조 (`CAR[0,+1]`) | `navy` | `#183d68` | `#183d68` |
| 특수 대조/강조 (소음일 · 철강 · 위안화) | `teal` | `#16867b` | `#11665e` |
| 통합 / 전체 평균 | `slate_dark` | `#64748b` | `#475569` |
| 벤치마크 비교 (`S&P 500` 등) | `slate_mid` | `#8491a3` | `#455367` |
| 비핵심 보조 (3일 누적 등) | `slate_light` | `#abb8c8` | `#475569` |

### 2.4 축·격자·기호 규칙
- **테두리 및 눈금선:** 상·우·하·좌 4면 스파인 모두 숨김, 틱 길이 `0`.
- **0 기준선:** 값 축에 `#303030`, `linewidth=1.25`, `zorder=2` 실선.
- **격자선:** 값 축 방향으로만 `#e3e3e3`, `linewidth=0.8`, `zorder=0`.
- **음수 기호:** 데이터 수치 라벨의 `-`는 반드시 유니코드 마이너스 `−` (`U+2212`)로 치환 (`fmt_signed` 사용).

### 2.5 단위·p값·유의성 표기 (2026-11-27 개정)
- **퍼센트포인트는 모두 `%p`:** 수익률·변화율의 **차이**는 축 제목·수치 라벨·각주 어디서든 `pp`/`percentage points` 대신 `%p`로 씁니다. 숫자에 붙여 씁니다 (`−0.79%p`). 각주 정의는 `%p = percentage points.` (`PCT_POINT_NOTE`).
- **`%`와 구분:** 차이가 아닌 수익률 자체(예: 12장 사례 누적 수익률, 2장 도입 사례)는 `%`를 유지합니다. `bp`는 그대로 쓰고 정의는 `1 bp = 0.01%p.`
- **p값 표기:** 검정한 수치에는 p값을 반드시 함께 표시합니다. 형식은 `Welch p = 0.003` (그래프) 또는 셀 값 `0.003***` (표). `0.001` 미만은 `p < 0.001`로 씁니다 (`fmt_p`, `fmt_p_cell`).
- **유의성 별표:** 학술 표기 관례대로 **추정치(수치 라벨) 끝에 별표**를 붙입니다 (`−0.79%p***`). 기준은 AGENTS.md와 같이 `*** p < 0.01, ** p < 0.05, * p < 0.1`이고, 유의하지 않으면 별표를 붙이지 않습니다 (`sig_stars`, `fmt_signed(..., p_value=p)`).
- **각주 범례 필수:** 별표를 쓴 차트는 각주에 `*** p < 0.01, ** p < 0.05, * p < 0.1.` (`STAR_NOTE`)를 넣습니다. 보정 p·위약 p 등 Welch 외 p값을 쓰는 표는 `Stars refer to the p-value shown in each cell:`로 별표가 셀의 p값 기준임을 밝힙니다.
- **검정 없는 기술 통계:** 사례 연구처럼 검정하지 않은 수치에는 p값·별표를 붙이지 않고, 각주에 기술 통계임을 밝힙니다.

---

## 3. 데이터 무결성 및 코드 작성 규칙

1. **수치 하드코딩 절대 금지:**
   - 모든 평균 차이, `p`값, 신뢰구간, 표본 수(`n`)는 반드시 `docs/reanalysis_2026-11-10/*.csv`, `data/trump_market_analysis_input.csv`, `docs/korea_spillover_2026-11-11/*.csv`에서 실행 시점에 읽거나 `welch_test`로 계산합니다.
2. **병합 기준(`Merged_*`) 및 정합성 검증:**
   - 발표 기준 데이터는 항상 `기준 == "병합"` 또는 `Merged_*` 열을 사용합니다.
   - 결과표 필터링 후 인덱스 중복 여부(`is_unique`)와 비교 대상 대조군 표본 수 일치 여부를 검증하고 불일치 시 `ValueError`를 발생시킵니다.
3. **공용 모듈 재사용 및 독립 실행:**
   - 신규 스크립트는 `scripts/slide_chart_style.py`를 임포트해 작성하고, 단독 실행 가능(`if __name__ == "__main__":`)하도록 유지합니다.
   - `matplotlib.use("Agg")`를 사용하여 헤드리스/CLI 환경에서도 GUI 창 없이 저장되게 합니다.
4. **각주(Footnote) 필수 기재 사항:**
   - 단위 정의 (`%p = percentage points.` 또는 `1 bp = 0.01%p.`).
   - 대조군 명칭 및 표본 수, 비보정 Welch 검정 여부 (`P-values are unadjusted Welch tests.`).
   - 유의수준 별표 범례 (`*** p < 0.01, ** p < 0.05, * p < 0.1.`).
   - 필요 시 누적 방식 (`Cumulative returns are compounded.`) 또는 키워드 정의 명시.
5. **기존 파일 보존:**
   - `scripts/generate_sp500_rebound_chart.py`, `generate_vix_noise_chart.py`, `generate_boeing_comparison_chart.py`, `generate_treasury_yield_chart.py` 및 `presentation_charts/chart7~10_*_en.png`는 별도 요청이 없는 한 수정하거나 덮어쓰지 않습니다.

---

## 4. 생성 후 시각 검수 절차

1. 터미널에서 새 스크립트(`python scripts/generate_<topic>_chart.py`)를 실행해 오류 없이 `presentation_charts/chart<N>_<topic>_en.png`가 생성되는지 확인합니다.
2. 이미지 읽기 도구로 생성된 PNG를 직접 열어 아래 항목을 검수합니다:
   - 제목·부제·축 라벨·각주 간 겹침이나 캔버스 밖 잘림 여부
   - 수치 라벨과 막대·에러바·선·격자선 간 충돌 여부
   - Y/X축 범위 및 눈금 간격의 균형성
   - 원자료 CSV(`reanalysis_full.csv` 등) 및 `welch_test` 출력값과 차트 내 숫자의 일치 여부

---

## 5. 스토리보드 차트 제작 현황

> 기준: `docs/presentation_storyboard_15min.md` 및 `build/gam-bh-review/report-final.pdf` (2026-11-23 스냅샷)

| 슬라이드 | 주제 | 상태 | 스크립트 / 출력 파일 |
| :---: | :--- | :---: | :--- |
| **Slide 7** | S&P 500 당일 하락 → 익일 반등(2일 누적 0) | 완료 | `scripts/generate_sp500_rebound_chart.py` → `chart7_sp500_rebound_en.png` |
| **Slide 8** | VIX 소음일 동반 상승(함정) | 완료 | `scripts/generate_vix_noise_chart.py` → `chart8_vix_noise_en.png` |
| **Slide 9** | 부정일 당일 자산별 차이(보잉 중심·철강 기각) | 완료 | `scripts/generate_boeing_comparison_chart.py` → `chart9_boeing_comparison_en.png` |
| **Slide 10** | 10년물 국채 금리(무역 부정 vs 연준 트윗) | 완료 | `scripts/generate_treasury_yield_chart.py` → `chart10_treasury_yield_en.png` |
| **Slide 11** | **위안화·시차 반응 시간 지도 (`T → T+2` 누적 경로)** | **다음 차례** | `reanalysis_full.csv` 기반 신규 제작 예정 |
| **Slide 12** | 한국 시장 전이 확장 (일별 EWY + 큰 사건 3건) | 대기 | `docs/korea_spillover_2026-11-11/*.csv` 기반 검토 |
| **Slide 13** | 강건성 검증 5종 스코어카드 | 대기 | `reanalysis_robustness/covid`, `multiple_testing_family`, `placebo_test` |
| **Slide 2, 5, 6** | 도입 사례(2025.4), 트윗 선별 깔때기, 1,007거래일 구성 | 필요 시 제작 | 보고서 2절 / Yahoo Finance 종가 기반 |
