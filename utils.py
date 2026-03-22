# utils.py
# 여러 페이지에서 공통으로 사용하는 상수, 함수, CSS

# ──────────────────────────────────────────────
# 국기 이모지 매핑 (ISO alpha-3 코드 → 국기 이모지)
# ──────────────────────────────────────────────
FLAG_MAP = {
    "NGA": "🇳🇬", "COD": "🇨🇩", "COG": "🇨🇬", "MEX": "🇲🇽", "BRA": "🇧🇷",
    "IND": "🇮🇳", "PAK": "🇵🇰", "BGD": "🇧🇩", "ETH": "🇪🇹", "KEN": "🇰🇪",
    "UGA": "🇺🇬", "TZA": "🇹🇿", "ZMB": "🇿🇲", "ZWE": "🇿🇼", "MOZ": "🇲🇿",
    "AGO": "🇦🇴", "CMR": "🇨🇲", "GHA": "🇬🇭", "CIV": "🇨🇮", "GIN": "🇬🇳",
    "SLE": "🇸🇱", "LBR": "🇱🇷", "MLI": "🇲🇱", "BFA": "🇧🇫", "NER": "🇳🇪",
    "TCD": "🇹🇩", "SDN": "🇸🇩", "SSD": "🇸🇸", "SOM": "🇸🇴", "ERI": "🇪🇷",
    "DJI": "🇩🇯", "RWA": "🇷🇼", "BDI": "🇧🇮", "CAF": "🇨🇫", "GAB": "🇬🇦",
    "GNQ": "🇬🇶", "STP": "🇸🇹", "CPV": "🇨🇻", "GMB": "🇬🇲", "GNB": "🇬🇼",
    "SEN": "🇸🇳", "MRT": "🇲🇷", "MWI": "🇲🇼", "LSO": "🇱🇸", "SWZ": "🇸🇿",
    "BWA": "🇧🇼", "NAM": "🇳🇦", "ZAF": "🇿🇦", "MDG": "🇲🇬", "COM": "🇰🇲",
    "MUS": "🇲🇺", "IDN": "🇮🇩", "PHL": "🇵🇭", "VNM": "🇻🇳", "THA": "🇹🇭",
    "MMR": "🇲🇲", "KHM": "🇰🇭", "LAO": "🇱🇦", "MYS": "🇲🇾", "SGP": "🇸🇬",
    "BRN": "🇧🇳", "TLS": "🇹🇱", "PNG": "🇵🇬", "SLB": "🇸🇧", "VUT": "🇻🇺",
    "FJI": "🇫🇯", "CHN": "🇨🇳", "JPN": "🇯🇵", "TWN": "🇹🇼", "MNG": "🇲🇳",
    "PRK": "🇰🇵", "KOR": "🇰🇷", "RUS": "🇷🇺", "UKR": "🇺🇦", "BLR": "🇧🇾",
    "POL": "🇵🇱", "DEU": "🇩🇪", "FRA": "🇫🇷", "GBR": "🇬🇧", "ITA": "🇮🇹",
    "ESP": "🇪🇸", "PRT": "🇵🇹", "GRC": "🇬🇷", "TUR": "🇹🇷", "IRN": "🇮🇷",
    "IRQ": "🇮🇶", "SYR": "🇸🇾", "LBN": "🇱🇧", "JOR": "🇯🇴", "ISR": "🇮🇱",
    "PSE": "🇵🇸", "SAU": "🇸🇦", "YEM": "🇾🇲", "OMN": "🇴🇲", "ARE": "🇦🇪",
    "QAT": "🇶🇦", "KWT": "🇰🇼", "BHR": "🇧🇭", "AFG": "🇦🇫", "KAZ": "🇰🇿",
    "UZB": "🇺🇿", "TKM": "🇹🇲", "TJK": "🇹🇯", "KGZ": "🇰🇬", "ARM": "🇦🇲",
    "AZE": "🇦🇿", "GEO": "🇬🇪", "EGY": "🇪🇬", "LBY": "🇱🇾", "TUN": "🇹🇳",
    "DZA": "🇩🇿", "MAR": "🇲🇦", "USA": "🇺🇸", "CAN": "🇨🇦", "GTM": "🇬🇹",
    "HND": "🇭🇳", "SLV": "🇸🇻", "NIC": "🇳🇮", "CRI": "🇨🇷", "PAN": "🇵🇦",
    "CUB": "🇨🇺", "HTI": "🇭🇹", "DOM": "🇩🇴", "JAM": "🇯🇲", "COL": "🇨🇴",
    "VEN": "🇻🇪", "ECU": "🇪🇨", "PER": "🇵🇪", "BOL": "🇧🇴", "CHL": "🇨🇱",
    "ARG": "🇦🇷", "PRY": "🇵🇾", "URY": "🇺🇾", "SUR": "🇸🇷", "GUY": "🇬🇾",
    "TTO": "🇹🇹", "AUS": "🇦🇺", "NZL": "🇳🇿", "LKA": "🇱🇰", "NPL": "🇳🇵",
    "BTN": "🇧🇹", "MDV": "🇲🇻",
}

# ──────────────────────────────────────────────
# 대륙별 ISO alpha-3 코드 분류 (여행자 가이드 필터용)
# ──────────────────────────────────────────────
CONTINENT_MAP = {
    "아시아": [
        "CHN", "JPN", "TWN", "MNG", "PRK", "KOR",
        "IDN", "PHL", "VNM", "THA", "MMR", "KHM", "LAO", "MYS", "SGP", "BRN", "TLS",
        "IND", "PAK", "BGD", "LKA", "NPL", "BTN", "MDV",
        "KAZ", "UZB", "TKM", "TJK", "KGZ",
        "ARM", "AZE", "GEO", "IRN", "IRQ", "SYR", "LBN", "JOR", "ISR", "PSE",
        "SAU", "YEM", "OMN", "ARE", "QAT", "KWT", "BHR", "AFG",
    ],
    "아프리카": [
        "NGA", "GHA", "CIV", "GIN", "SLE", "LBR", "MLI", "BFA", "NER",
        "SEN", "MRT", "GMB", "GNB", "CPV",
        "COD", "COG", "CMR", "CAF", "GAB", "GNQ", "STP", "TCD",
        "ETH", "KEN", "UGA", "TZA", "RWA", "BDI", "SOM", "ERI", "DJI",
        "ZMB", "ZWE", "MOZ", "AGO", "MWI", "LSO", "SWZ", "BWA", "NAM",
        "ZAF", "MDG", "COM", "MUS",
        "EGY", "LBY", "TUN", "DZA", "MAR", "SDN", "SSD",
    ],
    "유럽": [
        "RUS", "UKR", "BLR", "POL", "DEU", "FRA", "GBR",
        "ITA", "ESP", "PRT", "GRC", "TUR",
    ],
    "아메리카": [
        "USA", "CAN", "MEX",
        "GTM", "HND", "SLV", "NIC", "CRI", "PAN",
        "CUB", "HTI", "DOM", "JAM", "TTO",
        "COL", "VEN", "ECU", "PER", "BOL", "CHL",
        "ARG", "PRY", "URY", "SUR", "GUY", "BRA",
    ],
    "오세아니아": ["AUS", "NZL", "PNG", "SLB", "VUT", "FJI"],
}


def risk_level(score: float) -> str:
    """위험도 점수(0~100)를 레벨 텍스트로 변환"""
    if score >= 70:
        return "🔴 고위험"
    elif score >= 40:
        return "🟡 중위험"
    else:
        return "🟢 저위험"


def risk_color(score: float) -> str:
    """위험도 점수에 따른 CSS 색상 반환 (디자인 시스템 기준)"""
    if score >= 70:
        return "#DC2626"   # danger-600
    elif score >= 40:
        return "#D97706"   # warning
    else:
        return "#16A34A"   # success-600


# ──────────────────────────────────────────────
# 공통 CSS — 디자인 시스템 기준 적용
#
# 색상 팔레트 (design-system.html 기준):
#   Primary  : #4B6BDF  (인디고 블루)
#   Success  : #22C55E  (초록 — 안전/해제)
#   Danger   : #DC2626  (빨강 — 고위험)
#   Warning  : #D97706  (주황 — 중위험)
#   Page BG  : #F8FAFC  (아주 연한 회색)
#   Card BG  : #FFFFFF  (흰색)
#   Border   : #E2E8F0
#
# 폰트:
#   헤딩/본문 : Plus Jakarta Sans
#   숫자/코드  : DM Mono
# ──────────────────────────────────────────────
COMMON_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap');

/* ── Design tokens ── */
:root {
  --primary:      #4B6BDF;
  --primary-50:   #EEF2FF;
  --primary-100:  #E0E7FF;
  --primary-200:  #C7D2FE;
  --primary-700:  #2C48C4;
  --success:      #22C55E;
  --success-bg:   #F0FDF4;
  --success-dark: #16A34A;
  --danger:       #DC2626;
  --danger-bg:    #FFF1F2;
  --warning:      #D97706;
  --bg-page:      #F8FAFC;
  --bg-card:      #FFFFFF;
  --border:       #E2E8F0;
  --text-dark:    #1E293B;
  --text-mid:     #475569;
  --text-soft:    #64748B;
  --text-muted:   #94A3B8;
  --shadow-card:  0 1px 3px rgba(0,0,0,.06), 0 1px 2px rgba(0,0,0,.04);
  --shadow-hover: 0 4px 12px rgba(75,107,223,.12), 0 2px 4px rgba(0,0,0,.04);
  --radius:       12px;
}

/* ── Global 배경 · 폰트 ── */
.stApp {
  background-color: var(--bg-page) !important;
  font-family: 'Plus Jakarta Sans', sans-serif !important;
}
*, *::before, *::after {
  font-family: 'Plus Jakarta Sans', sans-serif;
}

/* ── 헤딩 (디자인 시스템 타입 스케일 기준) ── */
h1, h2, h3, h4 {
  color: var(--text-dark) !important;
  letter-spacing: -0.02em;
}
/* st.title() → Heading 1: 36px / 800 */
h1 {
  font-size: 2.25rem !important;
  font-weight: 800 !important;
  line-height: 1.15 !important;
}
/* st.header() → Heading 2: 30px / 700 */
h2 {
  font-size: 1.875rem !important;
  font-weight: 700 !important;
  line-height: 1.2 !important;
}
/* st.subheader() → Heading 3: 24px / 600 */
h3 {
  font-size: 1.5rem !important;
  font-weight: 600 !important;
  line-height: 1.3 !important;
}
/* 소제목 → Subtitle: 18px / primary color */
h4 {
  font-size: 1.125rem !important;
  font-weight: 600 !important;
  color: var(--primary) !important;
  letter-spacing: 0 !important;
}

/* ── Streamlit 기본 패딩 ── */
.block-container {
  padding-top: 1.5rem !important;
  padding-bottom: 2rem !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; opacity: 1 !important; }

/* ── st.metric 카드 ── */
[data-testid="metric-container"] {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
  padding: 16px 20px !important;
  box-shadow: var(--shadow-card) !important;
  transition: box-shadow .2s ease, transform .2s ease;
}
[data-testid="metric-container"]:hover {
  box-shadow: var(--shadow-hover) !important;
  transform: translateY(-1px);
}
[data-testid="stMetricValue"] {
  font-family: 'DM Mono', monospace !important;
  font-size: 1.75rem !important;
  font-weight: 500 !important;
  color: var(--text-dark) !important;
}
[data-testid="stMetricLabel"] {
  font-size: 0.7rem !important;
  font-weight: 600 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.07em !important;
  color: var(--text-soft) !important;
}

/* ── st.selectbox ── */
[data-testid="stSelectbox"] > div > div {
  border-radius: 8px !important;
  border-color: var(--border) !important;
  background: var(--bg-card) !important;
}

/* ── st.caption → Caption: 12px / xs / uppercase / letter-spaced ── */
.stCaption, [data-testid="stCaptionContainer"] p {
  color: var(--text-muted) !important;
  font-size: 0.75rem !important;
  font-weight: 500 !important;
  letter-spacing: 0.04em !important;
}

/* ── 커스텀 카드 컴포넌트 ── */
.card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  box-shadow: var(--shadow-card);
  margin-bottom: 12px;
}

/* ── 랭킹 테이블 헤더 ── */
.ranking-header {
  background: var(--primary);
  color: #FFFFFF;
  padding: 10px 16px;
  border-radius: 12px 12px 0 0;
  font-weight: 600;
  font-size: 13px;
  letter-spacing: 0.03em;
}

/* ── 랭킹 행 ── */
.ranking-row {
  display: flex;
  align-items: center;
  padding: 9px 12px;
  border-bottom: 1px solid var(--border);
  font-size: 14px;
  background: var(--bg-card);
  transition: background .15s ease;
}
.ranking-row:hover { background: #F1F5F9; }

/* ── 점수 배지 ── */
.score-badge {
  background: var(--primary-50);
  color: var(--primary);
  border-radius: 9999px;
  padding: 3px 11px;
  font-weight: 700;
  font-size: 12px;
  font-family: 'DM Mono', monospace;
}

/* ── 위험도 텍스트 색상 ── */
.risk-high { color: var(--danger);   font-weight: 700; }
.risk-mid  { color: var(--warning);  font-weight: 700; }
.risk-low  { color: var(--success-dark); font-weight: 700; }

/* ── 강조 텍스트 ── */
.highlight { color: var(--primary); font-weight: 700; }

/* ── DS Page Header Box (네모박스) ── */
.ds-page-box {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 20px;
  padding: 32px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0,0,0,.06);
}
.ds-page-hd { display: flex; align-items: flex-start; gap: 24px; }
.ds-page-num {
  font-size: 3rem; font-weight: 800; color: #E2E8F0;
  line-height: 1; font-family: 'DM Mono', monospace; flex-shrink: 0;
}
.ds-page-title { font-size: 1.5rem; font-weight: 700; color: #1E293B; margin: 0 0 6px 0; }
.ds-page-desc { font-size: 14px; color: #64748B; line-height: 1.6; margin: 0; }

/* ── Country Table (ds-table) ── */
.ds-table {
  width: 100%; border-collapse: collapse; background: #FFFFFF;
  border-radius: 12px; overflow: hidden;
  border: 1px solid #E2E8F0; box-shadow: 0 1px 2px rgba(0,0,0,.05);
}
.ds-table th {
  padding: 10px 16px; font-size: 11px; font-weight: 600;
  letter-spacing: 0.06em; text-transform: uppercase;
  color: #64748B; background: #F8FAFC; text-align: left;
  border-bottom: 1px solid #E2E8F0;
}
.ds-table td {
  padding: 12px 16px; font-size: 14px;
  color: #334155; border-bottom: 1px solid #F1F5F9;
}
.ds-table tr:last-child td { border-bottom: none; }
.ds-table tr:hover td { background: #EEF2FF; }
.ds-tc { display: flex; align-items: center; gap: 12px; }
.ds-tc-flag { font-size: 18px; line-height: 1; }
.ds-tc-name { font-weight: 500; color: #1E293B; }
.ds-tnum { font-family: 'DM Mono', monospace; }

/* ── Horizontal Bar Chart ── */
.hbar-wrap { display: flex; flex-direction: column; gap: 10px; }
.hbar-row { display: flex; align-items: center; gap: 12px; }
.hbar-label {
  width: 120px; font-size: 13px; font-weight: 500; color: #334155;
  display: flex; align-items: center; gap: 8px; flex-shrink: 0; overflow: hidden;
}
.hbar-track { flex: 1; height: 8px; background: #F1F5F9; border-radius: 9999px; overflow: hidden; }
.hbar-fill { height: 100%; border-radius: 9999px; background: #4B6BDF; }
.hbar-value {
  width: 36px; font-family: 'DM Mono', monospace;
  font-size: 12px; color: #64748B; text-align: right; flex-shrink: 0;
}

/* ── Prevention Info Cards ── */
.info-card {
  background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px;
  padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,.06);
  display: flex; gap: 16px; align-items: flex-start;
}
.info-card-icon {
  width: 52px; height: 52px; border-radius: 9999px; background: #EEF2FF;
  display: flex; align-items: center; justify-content: center;
  font-size: 22px; flex-shrink: 0;
}
.info-card-title { font-size: 15px; font-weight: 600; color: #2C48C4; margin-bottom: 5px; }
.info-card-desc { font-size: 13px; color: #64748B; line-height: 1.625; }

/* ── DS Badge ── */
.dsbadge {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 3px 10px; border-radius: 9999px;
  font-size: 11px; font-weight: 600; white-space: nowrap;
}
.dsbadge-dot { width: 6px; height: 6px; border-radius: 9999px; display: inline-block; margin-right: 2px; }
.dsbadge-danger  { background: #FFE4E6; color: #DC2626; }
.dsbadge-warning { background: #FFFBEB; color: #F59E0B; }
.dsbadge-success { background: #DCFCE7; color: #16A34A; }
.dsbadge-neutral { background: #F1F5F9; color: #64748B; }

/* ── Two Column Grid ── */
.two-col-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: #FFFFFF !important;
  border-right: 1px solid #E2E8F0 !important;
}

/* Nav link base */
[data-testid="stSidebarNavLink"] {
  display: flex !important;
  align-items: center !important;
  padding: 10px 20px !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  color: #475569 !important;
  text-decoration: none !important;
  gap: 12px !important;
  border-left: 3px solid transparent !important;
  border-radius: 0 !important;
  transition: background 0.15s ease, color 0.15s ease !important;
}

/* Bullet dot */
[data-testid="stSidebarNavLink"]::before {
  content: '' !important;
  width: 6px !important;
  height: 6px !important;
  min-width: 6px !important;
  border-radius: 50% !important;
  background: #CBD5E1 !important;
  display: inline-block !important;
  flex-shrink: 0 !important;
}

/* Hover */
[data-testid="stSidebarNavLink"]:hover {
  background: #F8FAFC !important;
  color: #4B6BDF !important;
}
[data-testid="stSidebarNavLink"]:hover::before { background: #818CF8 !important; }

/* Active page */
[data-testid="stSidebarNavLink"][aria-current="page"] {
  background: #EEF2FF !important;
  color: #4B6BDF !important;
  font-weight: 600 !important;
  border-left-color: #4B6BDF !important;
}
[data-testid="stSidebarNavLink"][aria-current="page"]::before {
  background: #4B6BDF !important;
}

/* Hide Streamlit's default page emoji icon in nav */
[data-testid="stSidebarNavLink"] img,
[data-testid="stSidebarNavLink"] svg { display: none !important; }

/* Section labels via CSS ::before on each nav list item */
[data-testid="stSidebarNav"] ul > li:nth-child(1)::before {
  content: '검역 현황';
  display: block;
  padding: 20px 20px 6px;
  font-size: 10.5px;
  font-weight: 700;
  color: #94A3B8;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  font-family: 'Plus Jakarta Sans', sans-serif;
}
[data-testid="stSidebarNav"] ul > li:nth-child(2)::before {
  content: '국가 분석';
  display: block;
  padding: 20px 20px 6px;
  font-size: 10.5px;
  font-weight: 700;
  color: #94A3B8;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  font-family: 'Plus Jakarta Sans', sans-serif;
}
[data-testid="stSidebarNav"] ul > li:nth-child(3)::before {
  content: '여행 정보';
  display: block;
  padding: 20px 20px 6px;
  font-size: 10.5px;
  font-weight: 700;
  color: #94A3B8;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  font-family: 'Plus Jakarta Sans', sans-serif;
}
</style>
"""

# ── 사이드바 로고 헤더 HTML (모든 페이지에서 st.sidebar.markdown()으로 삽입) ──
SIDEBAR_LOGO = (
    "<div style='padding:24px 20px 20px;border-bottom:1px solid #E2E8F0;margin-bottom:4px;'>"
    "<div style='display:flex;align-items:center;gap:10px;'>"
    "<div style='width:34px;height:34px;background:#4B6BDF;border-radius:8px;"
    "display:flex;align-items:center;justify-content:center;"
    "color:white;font-size:13px;font-weight:700;font-family:DM Mono,monospace;flex-shrink:0;'>검</div>"
    "<div>"
    "<div style='font-size:13px;font-weight:700;color:#1E293B;"
    "font-family:Plus Jakarta Sans,sans-serif;line-height:1.3;'>검역 대시보드</div>"
    "<div style='font-size:11px;color:#94A3B8;margin-top:1px;'>질병관리청 공공데이터</div>"
    "</div>"
    "</div>"
    "</div>"
)
