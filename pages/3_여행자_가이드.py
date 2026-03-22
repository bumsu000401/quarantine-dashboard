# pages/3_여행자_가이드.py
# 페이지 3: 여행자 검역 안전 가이드
# 목적지 국가의 검역 현황을 확인하고, 여행 전 체크리스트를 제공합니다.

import sys
import os

# 상위 폴더(quarantine-dashboard)에서 api.py, score.py, utils.py를 불러올 수 있도록 경로 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from datetime import datetime

from api import get_all_records, to_dataframe
from score import calculate_scores
from utils import FLAG_MAP, COMMON_CSS, SIDEBAR_LOGO, CONTINENT_MAP, risk_level, risk_color

st.set_page_config(
    page_title="여행자 가이드 | 검역 대시보드",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="auto",
)

st.markdown(COMMON_CSS, unsafe_allow_html=True)
st.sidebar.markdown(SIDEBAR_LOGO, unsafe_allow_html=True)

# ── 제목 ─────────────────────────────────────
st.markdown(
    "<div class='ds-page-box'>"
    "<div class='ds-page-hd'>"
    "<div class='ds-page-num'>03</div>"
    "<div>"
    "<div class='ds-page-title'>여행자 검역 안전 가이드</div>"
    "<div class='ds-page-desc'>해외여행 전 목적지의 검역 현황을 확인하세요. "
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

if df_scored.empty:
    st.warning("⚠️ 데이터를 불러오지 못했습니다.")
    st.stop()

# ── 필터 (대륙 + 위험도) ──────────────────────
col_f1, col_f2 = st.columns(2)

with col_f1:
    continent_options = ["전체 대륙"] + list(CONTINENT_MAP.keys())
    selected_continent = st.selectbox("🌏 대륙 선택", continent_options)

with col_f2:
    risk_options = ["전체 위험도", "🔴 고위험 (70점 이상)", "🟡 중위험 (40~69점)", "🟢 저위험 (40점 미만)"]
    selected_risk = st.selectbox("⚠️ 위험도 선택", risk_options)

# ── 필터 적용 ─────────────────────────────────
df_filtered = df_scored.copy()

if selected_continent != "전체 대륙":
    codes = CONTINENT_MAP[selected_continent]
    df_filtered = df_filtered[df_filtered["isoCode"].isin(codes)]

if "고위험" in selected_risk:
    df_filtered = df_filtered[df_filtered["riskScore"] >= 70]
elif "중위험" in selected_risk:
    df_filtered = df_filtered[(df_filtered["riskScore"] >= 40) & (df_filtered["riskScore"] < 70)]
elif "저위험" in selected_risk:
    df_filtered = df_filtered[df_filtered["riskScore"] < 40]

# ── 필터 결과 요약 배너 ───────────────────────
active_cnt = int((df_filtered["useYn"] == "Y").sum())
total_cnt = len(df_filtered)

st.markdown(
    f"""
    <div style='background:#EEF2FF;border-radius:12px;padding:14px 24px;
                margin:12px 0 20px 0;display:flex;gap:40px;align-items:center;'>
        <div>
            <span style='font-size:26px;font-weight:700;color:#4F46E5;'>{total_cnt}</span>
            <span style='color:#64748B;margin-left:6px;font-size:15px;'>개국 해당</span>
        </div>
        <div>
            <span style='font-size:26px;font-weight:700;color:#DC2626;'>{active_cnt}</span>
            <span style='color:#64748B;margin-left:6px;font-size:15px;'>개국 현재 지정 중</span>
        </div>
        <div style='margin-left:auto;color:#64748B;font-size:13px;'>
            🕐 기준일: {datetime.now().strftime('%Y-%m-%d')}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── 국가 테이블 (COUNTRY TABLE 디자인) ───────
if df_filtered.empty:
    st.info("해당 조건에 맞는 국가가 없습니다.")
else:
    trows = ""
    for _, row in df_filtered.iterrows():
        flag = FLAG_MAP.get(row.get("isoCode", ""), "🌐")
        score = row["riskScore"]
        color = risk_color(score)
        level = risk_level(score)
        disease = str(row.get("ovseaIcdKornNm", "") or "").strip()
        disease_short = (disease[:20] + "…") if len(disease) > 20 else (disease or "—")

        if row["useYn"] == "Y":
            status_html = (
                "<span class='dsbadge dsbadge-danger'>"
                "<span class='dsbadge-dot' style='background:#DC2626'></span>현재 지정</span>"
            )
            advice = "여행 자제" if score >= 70 else "주의 필요"
            advice_color = "#DC2626" if score >= 70 else "#D97706"
        else:
            status_html = (
                "<span class='dsbadge dsbadge-neutral'>"
                "<span class='dsbadge-dot' style='background:#94A3B8'></span>지정 해제</span>"
            )
            advice = "비교적 안전"
            advice_color = "#16A34A"

        trows += (
            f"<tr>"
            f"<td style='padding:11px 16px;'>"
            f"<div class='ds-tc'><span class='ds-tc-flag'>{flag}</span>"
            f"<span class='ds-tc-name'>{row['ntnNm']}</span></div></td>"
            f"<td style='padding:11px 16px;font-size:13px;color:#64748B;'>{disease_short}</td>"
            f"<td style='padding:11px 16px;'>{status_html}</td>"
            f"<td style='padding:11px 16px;font-size:13px;font-weight:700;color:{color};'>{level}</td>"
            f"<td style='padding:11px 16px;text-align:right;font-family:DM Mono,monospace;"
            f"font-size:13px;font-weight:700;color:#4B6BDF;'>{score:.0f}</td>"
            f"<td style='padding:11px 16px;font-size:12px;font-weight:600;color:{advice_color};'>{advice}</td>"
            f"</tr>"
        )

    st.markdown(
        "<table class='ds-table'>"
        "<thead><tr>"
        "<th>국가</th>"
        "<th>주요 감염병</th>"
        "<th>지정 상태</th>"
        "<th>위험도</th>"
        "<th style='text-align:right;'>점수</th>"
        "<th>여행 권고</th>"
        "</tr></thead>"
        "<tbody>" + trows + "</tbody>"
        "</table>",
        unsafe_allow_html=True,
    )

# ── 여행 전 체크리스트 (PREVENTION INFO CARDS) ─
st.divider()
st.subheader("여행 전 검역 체크리스트")

checklist = [
    ("🔍", "목적지 검역 여부 확인",
     "이 대시보드에서 목적지 국가의 검역관리지역 지정 여부를 확인하세요."),
    ("💉", "예방접종 확인",
     "질병관리청 예방접종 정보센터에서 목적지에 필요한 예방접종 정보를 확인하세요."),
    ("🏥", "여행 보험 점검",
     "여행 보험에 감염병 관련 의료비 보장이 포함되어 있는지 확인하세요."),
    ("📞", "현지 연락처 준비",
     "현지에서 이상 증상 발생 시 연락할 수 있는 현지 병원·대사관 정보를 준비하세요."),
    ("✈️", "귀국 후 신고 준비",
     "귀국 후 발열·발진 등 이상 증상이 있으면 검역관에게 즉시 신고하세요."),
    ("🌐", "여행 경보 단계 확인",
     "외교부 해외안전여행(0404.go.kr)에서 목적지의 여행 경보 단계를 확인하세요."),
]

cards_html = "<div class='two-col-grid'>"
for icon, title, desc in checklist:
    cards_html += (
        f"<div class='info-card'>"
        f"<div class='info-card-icon'>{icon}</div>"
        f"<div>"
        f"<div class='info-card-title'>{title}</div>"
        f"<div class='info-card-desc'>{desc}</div>"
        f"</div>"
        f"</div>"
    )
cards_html += "</div>"
st.markdown(cards_html, unsafe_allow_html=True)

st.divider()
st.caption(
    "📌 데이터 출처: 질병관리청 공공데이터 포털(data.go.kr) | "
    "본 가이드는 참고용이며, 최신 여행 주의보는 외교부 해외안전여행(www.0404.go.kr)을 확인하세요."
)
