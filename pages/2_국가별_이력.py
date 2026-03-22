# pages/2_국가별_이력.py
# 페이지 2: 특정 국가의 과거 검역 지정/해제 이력 전체 조회

import sys
import os

# 상위 폴더(quarantine-dashboard)에서 api.py, score.py, utils.py를 불러올 수 있도록 경로 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from datetime import datetime

from api import get_all_records, to_dataframe
from score import calculate_scores
from utils import FLAG_MAP, COMMON_CSS, SIDEBAR_LOGO

st.set_page_config(
    page_title="국가별 이력 | 검역 대시보드",
    page_icon="🕒",
    layout="wide",
    initial_sidebar_state="auto",
)

st.markdown(COMMON_CSS, unsafe_allow_html=True)
st.sidebar.markdown(SIDEBAR_LOGO, unsafe_allow_html=True)

# ── 제목 ─────────────────────────────────────
st.markdown(
    "<div class='ds-page-box'>"
    "<div class='ds-page-hd'>"
    "<div class='ds-page-num'>02</div>"
    "<div>"
    "<div class='ds-page-title'>국가별 검역 지정 이력</div>"
    "<div class='ds-page-desc'>특정 국가가 검역관리지역으로 지정·해제된 전체 기록을 확인합니다. "
    "데이터: 질병관리청 검역관리지역 지정 정보</div>"
    "</div>"
    "</div>"
    "</div>",
    unsafe_allow_html=True,
)

# ── 데이터 로드 ───────────────────────────────
try:
    service_key = st.secrets["SERVICE_KEY"]
except KeyError:
    st.error("⚠️ API 키가 설정되지 않았습니다. `.streamlit/secrets.toml`을 확인해주세요.")
    st.stop()

with st.spinner("🔄 데이터 불러오는 중..."):
    records = get_all_records(service_key)
    df_raw = to_dataframe(records)
    df_scored = calculate_scores(df_raw)

if df_raw.empty:
    st.warning("⚠️ 데이터를 불러오지 못했습니다.")
    st.stop()

# ── 요약 지표 3개 (METRIC CARDS) ──────────────
total_records = len(df_raw)
active_now = int((df_scored["useYn"] == "Y").sum())
most_row = df_scored.sort_values("historyCount", ascending=False).iloc[0]

def _mc(col, label, value, value_color, badge, badge_sub, bar_pct, accent):
    badge_bg = {
        "#4B6BDF": "#EEF2FF",
        "#DC2626": "#FFF1F2",
        "#16A34A": "#F0FDF4",
    }.get(accent, "#F1F5F9")
    bar_w = max(8, min(100, int(bar_pct * 100)))
    col.markdown(
        f"<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-radius:12px;"
        f"padding:20px 24px;box-shadow:0 1px 3px rgba(0,0,0,.06);'>"
        f"<div style='font-size:11px;font-weight:600;letter-spacing:0.08em;text-transform:uppercase;"
        f"color:#94A3B8;margin-bottom:8px;font-family:Plus Jakarta Sans,sans-serif;'>{label}</div>"
        f"<div style='font-family:DM Mono,monospace;font-size:1.875rem;font-weight:700;"
        f"color:{value_color};line-height:1;margin-bottom:8px;'>{value}</div>"
        f"<div style='display:flex;align-items:center;gap:6px;margin-bottom:12px;'>"
        f"<span style='background:{badge_bg};color:{accent};border-radius:9999px;"
        f"padding:2px 8px;font-size:10px;font-weight:700;font-family:DM Mono,monospace;'>{badge}</span>"
        f"<span style='font-size:12px;color:#94A3B8;'>{badge_sub}</span>"
        f"</div>"
        f"<div style='height:4px;background:#F1F5F9;border-radius:9999px;overflow:hidden;'>"
        f"<div style='height:4px;width:{bar_w}%;background:{accent};border-radius:9999px;'></div>"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

c1, c2, c3 = st.columns(3)
_mc(c1, "전체 지정 이력 수", f"{total_records}건", "#4B6BDF",
    f"총 {total_records}건", "전체 기록", 1.0, "#4B6BDF")
_mc(c2, "현재 활성 지정국", f"{active_now}개국", "#DC2626",
    f"▲ {active_now}개국", "현재 활성",
    active_now / max(total_records, 1), "#DC2626")
_mc(c3, "누적 지정 1위", most_row["ntnNm"], "#16A34A",
    f"{int(most_row['historyCount'])}회", "최다 지정",
    min(most_row["historyCount"] / 20.0, 1.0), "#16A34A")

st.divider()

# ── 상단: 지정 횟수 TOP 20 (HORIZONTAL BAR CHART) ──
st.subheader("누적 지정 횟수 TOP 20")

top20 = df_scored.sort_values("historyCount", ascending=False).head(20).copy()
max_cnt = int(top20["historyCount"].max())

hbar_rows = ""
for i, (_, r) in enumerate(top20.iterrows()):
    flag = FLAG_MAP.get(r.get("isoCode", ""), "🌐")
    cnt = int(r["historyCount"])
    pct = cnt / max_cnt * 100
    fill = "#4B6BDF" if i < 5 else ("#818CF8" if i < 10 else "#A5B4FC")
    nm = r["ntnNm"]
    if len(nm) > 7:
        nm = nm[:7] + "…"
    hbar_rows += (
        f"<div class='hbar-row'>"
        f"<div class='hbar-label'><span style='font-size:16px;flex-shrink:0;'>{flag}</span>"
        f"<span style='overflow:hidden;text-overflow:ellipsis;white-space:nowrap;'>{nm}</span></div>"
        f"<div class='hbar-track'><div class='hbar-fill' style='width:{pct:.1f}%;background:{fill};'></div></div>"
        f"<div class='hbar-value'>{cnt}</div>"
        f"</div>"
    )

st.markdown(
    "<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-radius:12px;"
    "box-shadow:0 1px 3px rgba(0,0,0,.06),0 1px 2px rgba(0,0,0,.04);padding:24px;'>"
    "<div style='font-size:12px;font-weight:600;color:#64748B;margin-bottom:20px;"
    "text-transform:uppercase;letter-spacing:0.06em;font-family:Plus Jakarta Sans,sans-serif;'>"
    "누적 지정 횟수 · TOP 20</div>"
    "<div class='hbar-wrap'>" + hbar_rows + "</div>"
    "</div>",
    unsafe_allow_html=True,
)

st.divider()

# ── 하단: 특정 국가 이력 타임라인 ──────────────
st.subheader("특정 국가 이력 조회")

all_countries = sorted(df_raw["ntnNm"].dropna().unique().tolist())

# 페이지 1에서 선택한 국가가 있으면 기본값으로 사용
default_idx = 0
if "selected_country" in st.session_state:
    try:
        default_idx = all_countries.index(st.session_state["selected_country"])
    except ValueError:
        default_idx = 0

selected = st.selectbox("국가를 선택하세요", all_countries, index=default_idx)

# 선택 국가의 전체 이력 (날짜 내림차순)
history = df_raw[df_raw["ntnNm"] == selected].copy()
history = history.sort_values("srvlncBgngYmd", ascending=False)

# 해당 국가의 ISO 코드 / 국기
iso_row = df_scored[df_scored["ntnNm"] == selected]
iso = iso_row["isoCode"].iloc[0] if not iso_row.empty else ""
flag = FLAG_MAP.get(iso, "🌐")

st.markdown(
    f"<h3 style='margin-bottom:12px;'>{flag} {selected} "
    f"<span style='color:#4F46E5;'>총 {len(history)}건</span> 지정 이력</h3>",
    unsafe_allow_html=True,
)

# 이력 테이블 HTML — COUNTRY TABLE 디자인 적용
trows = ""
for i, (_, row) in enumerate(history.iterrows(), 1):
    start = row["srvlncBgngYmd"].strftime("%Y.%m.%d") if pd.notna(row["srvlncBgngYmd"]) else "—"
    end_raw = row.get("srvlncEndYmd")
    end = end_raw.strftime("%Y.%m.%d") if pd.notna(end_raw) else "진행 중"
    disease = str(row.get("ovseaIcdKornNm", "") or "").strip() or "—"
    is_active = row.get("useYn") == "Y"

    if is_active:
        status_html = (
            "<span class='dsbadge dsbadge-danger'>"
            "<span class='dsbadge-dot' style='background:#DC2626'></span>활성</span>"
        )
    else:
        status_html = (
            "<span class='dsbadge dsbadge-neutral'>"
            "<span class='dsbadge-dot' style='background:#94A3B8'></span>종료</span>"
        )

    row_bg = "#FFFBEB" if is_active else "#FFFFFF"
    trows += (
        f"<tr style='background:{row_bg};'>"
        f"<td style='padding:10px 14px;font-size:12px;color:#94A3B8;"
        f"font-family:DM Mono,monospace;font-weight:600;'>#{i}</td>"
        f"<td style='padding:10px 14px;font-family:DM Mono,monospace;font-size:13px;'>{start}</td>"
        f"<td style='padding:10px 14px;font-family:DM Mono,monospace;font-size:13px;'>{end}</td>"
        f"<td style='padding:10px 14px;font-size:13px;color:#475569;'>{disease}</td>"
        f"<td style='padding:10px 14px;'>{status_html}</td>"
        f"</tr>"
    )

st.markdown(
    "<table class='ds-table'>"
    "<thead><tr>"
    "<th style='width:36px;'>#</th>"
    "<th>지정 시작일</th>"
    "<th>종료일</th>"
    "<th>대상 질병</th>"
    "<th>상태</th>"
    "</tr></thead>"
    "<tbody>" + trows + "</tbody>"
    "</table>",
    unsafe_allow_html=True,
)

st.divider()
st.caption("📌 데이터 출처: 질병관리청 공공데이터 포털(data.go.kr)")
