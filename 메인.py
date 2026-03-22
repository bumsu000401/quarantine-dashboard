# app.py
# 검역 위험도 세계지도 대시보드 - Streamlit 메인 앱
# 비개발자도 쉽게 실행할 수 있도록 한국어 주석을 달았습니다.

import streamlit as st
import plotly.express as px
import pandas as pd
from datetime import datetime

# 같은 폴더의 api.py, score.py, utils.py를 불러옵니다
from api import get_all_records, to_dataframe
from score import calculate_scores
from utils import COMMON_CSS, SIDEBAR_LOGO, FLAG_MAP, risk_level

# ──────────────────────────────────────────────
# 1. 페이지 기본 설정
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="검역 위험도 세계지도 대시보드",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="auto",
)

# ──────────────────────────────────────────────
# 2. CSS 스타일 주입 + 사이드바 로고
# ──────────────────────────────────────────────
st.markdown(COMMON_CSS, unsafe_allow_html=True)
st.sidebar.markdown(SIDEBAR_LOGO, unsafe_allow_html=True)

# ──────────────────────────────────────────────
# 3. Hero 배너 (디자인 시스템 기준 — 그라디언트 카드)
# ──────────────────────────────────────────────
_now = datetime.now().strftime('%Y-%m-%d %H:%M')
st.markdown(
    "<div style='background:linear-gradient(135deg,#1a3170 0%,#2d4fc4 50%,#4B6BDF 100%);"
    "border-radius:20px;padding:44px 52px 40px;margin-bottom:28px;"
    "position:relative;overflow:hidden;'>"
    "<div style='position:absolute;right:-50px;top:-50px;width:260px;height:260px;"
    "background:rgba(255,255,255,0.07);border-radius:50%;pointer-events:none;'></div>"
    "<div style='position:absolute;right:100px;bottom:-70px;width:200px;height:200px;"
    "background:rgba(255,255,255,0.04);border-radius:50%;pointer-events:none;'></div>"
    "<div style='display:flex;align-items:center;gap:10px;margin-bottom:18px;'>"
    "<div style='width:28px;height:1px;background:rgba(255,255,255,0.45);'></div>"
    "<span style='color:rgba(255,255,255,0.55);font-size:11px;font-weight:600;"
    "letter-spacing:0.13em;text-transform:uppercase;"
    "font-family:Plus Jakarta Sans,sans-serif;'>질병관리청 공공데이터 대시보드</span>"
    "</div>"
    "<div style='color:#FFFFFF;font-size:2.4rem;font-weight:800;line-height:1.15;"
    "letter-spacing:-0.03em;margin-bottom:16px;"
    "font-family:Plus Jakarta Sans,sans-serif;'>검역 위험도 세계지도 대시보드</div>"
    "<div style='color:rgba(255,255,255,0.78);font-size:15px;font-weight:400;"
    "line-height:1.7;max-width:620px;font-family:Plus Jakarta Sans,sans-serif;'>"
    "전 세계 검역관리지역 현황을 한눈에 확인하세요. "
    "질병관리청 공공데이터를 바탕으로 국가별 위험도를 분석하고, "
    "해외여행 전 꼭 알아야 할 정보를 제공합니다.</div>"
    f"<div style='margin-top:24px;color:rgba(255,255,255,0.38);font-size:11px;"
    f"font-family:DM Mono,monospace;'>🕐 {_now} 기준</div>"
    "</div>",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────
# 4. API 키 불러오기 + 데이터 수집
# ──────────────────────────────────────────────
try:
    service_key = st.secrets["SERVICE_KEY"]
except KeyError:
    st.error(
        "⚠️ API 키가 설정되지 않았습니다.\n\n"
        "`.streamlit/secrets.toml` 파일에 다음을 추가해 주세요:\n"
        "```\nSERVICE_KEY = '여기에_API_키를_입력하세요'\n```"
    )
    st.stop()

# 데이터 불러오기 (로딩 중 메시지 표시)
with st.spinner("🔄 검역관리지역 데이터를 불러오는 중..."):
    records = get_all_records(service_key)
    df_raw = to_dataframe(records)
    df_scored = calculate_scores(df_raw)

# 데이터가 없을 때
if df_scored.empty:
    st.warning("⚠️ 데이터를 불러오지 못했습니다. API 키와 네트워크 연결을 확인해주세요.")
    st.stop()

# ──────────────────────────────────────────────
# 5. 요약 지표 카드 (상단)
# ──────────────────────────────────────────────
active_count = int((df_scored["useYn"] == "Y").sum())
total_count = len(df_scored)
avg_score = df_scored["riskScore"].mean()
max_score_country = df_scored.iloc[0]["ntnNm"] if not df_scored.empty else "-"

def _metric_card(col, label, value, value_color, badge, badge_sub, bar_pct, accent):
    """
    디자인 시스템 메트릭 카드
    - value_color : 큰 숫자 색상
    - badge       : 배지 안 텍스트
    - badge_sub   : 배지 옆 회색 설명
    - bar_pct     : 하단 컬러 라인 길이 (0.0 ~ 1.0)
    - accent      : 배지 배경색 + 하단 라인 색
    """
    # 배지 배경은 accent 색에 낮은 투명도 (연한 버전)
    badge_bg = {
        "#4B6BDF": "#EEF2FF",
        "#DC2626": "#FFF1F2",
        "#D97706": "#FFFBEB",
        "#16A34A": "#F0FDF4",
    }.get(accent, "#F1F5F9")

    bar_width = max(8, min(100, int(bar_pct * 100)))

    # HTML을 변수로 분리 후 strip() — 들여쓰기가 4칸 이상이면 Markdown이 코드블록으로 인식하는 버그 방지
    html = (
        f"<div style='background:#FFFFFF;border:1px solid #E2E8F0;border-radius:16px;"
        f"padding:26px 26px 22px;box-shadow:0 2px 8px rgba(0,0,0,.06),0 1px 2px rgba(0,0,0,.04);'>"
        f"<div style='font-size:10.5px;color:#94A3B8;font-weight:700;text-transform:uppercase;"
        f"letter-spacing:0.1em;margin-bottom:14px;font-family:Plus Jakarta Sans,sans-serif;'>{label}</div>"
        f"<div style='font-size:2.6rem;font-weight:700;color:{value_color};"
        f"font-family:DM Mono,monospace;line-height:1;margin-bottom:16px;"
        f"letter-spacing:-0.02em;'>{value}</div>"
        f"<div style='display:flex;align-items:center;gap:8px;margin-bottom:18px;'>"
        f"<span style='background:{badge_bg};color:{accent};border-radius:9999px;"
        f"padding:3px 9px;font-size:12px;font-weight:700;font-family:DM Mono,monospace;'>{badge}</span>"
        f"<span style='font-size:12px;color:#94A3B8;'>{badge_sub}</span>"
        f"</div>"
        f"<div style='height:3px;background:#F1F5F9;border-radius:9999px;'>"
        f"<div style='height:3px;width:{bar_width}%;background:{accent};border-radius:9999px;'></div>"
        f"</div>"
        f"</div>"
    )
    col.markdown(html, unsafe_allow_html=True)

# 최고 위험 국가 점수
top_score = df_scored.iloc[0]["riskScore"] if not df_scored.empty else 0
active_ratio = active_count / total_count if total_count > 0 else 0

m1, m2, m3, m4 = st.columns(4)
_metric_card(m1,
    label="총 검역관리지역 국가 수",
    value=f"{total_count}개국",
    value_color="#4B6BDF",
    badge=f"▲ {active_count}개국",
    badge_sub="현재 활성 지정",
    bar_pct=active_ratio,
    accent="#4B6BDF",
)
_metric_card(m2,
    label="현재 활성 지정 국가",
    value=f"{active_count}개국",
    value_color="#DC2626",
    badge=f"▲ {active_ratio*100:.0f}%",
    badge_sub="전체 국가 대비",
    bar_pct=active_ratio,
    accent="#DC2626",
)
_metric_card(m3,
    label="평균 위험도 점수",
    value=f"{avg_score:.1f}점",
    value_color="#D97706",
    badge="고위험" if avg_score >= 70 else "중위험" if avg_score >= 40 else "저위험",
    badge_sub="평균 기준",
    bar_pct=avg_score / 100,
    accent="#D97706",
)
_metric_card(m4,
    label="최고 위험 국가",
    value=max_score_country,
    value_color="#16A34A",
    badge=f"{top_score:.0f}점",
    badge_sub="위험도 점수",
    bar_pct=top_score / 100,
    accent="#16A34A",
)

st.divider()

# ──────────────────────────────────────────────
# 6. 세계 코로플레스 지도
# ──────────────────────────────────────────────
st.subheader("국가별 검역 위험도 세계지도")

# ISO 코드가 있는 국가만 지도에 표시
df_map = df_scored[df_scored["isoCode"] != ""].copy()

fig = px.choropleth(
    df_map,
    locations="isoCode",
    color="riskScore",
    hover_name="ntnNm",
    hover_data={
        "isoCode": False,
        "riskScore": ":.1f",
        "useYn": True,
        "historyCount": True,
    },
    labels={
        "riskScore": "위험도 점수",
        "useYn": "활성 여부",
        "historyCount": "지정 이력 수",
    },
    # 스크린샷 스타일: 연한 라벤더 → 인디고 블루
    color_continuous_scale=[
        [0.0,  "#D8DCF5"],
        [0.25, "#A9B4EC"],
        [0.5,  "#7B8DE0"],
        [0.75, "#4B5FD4"],
        [1.0,  "#1E35A8"],
    ],
    range_color=[0, 100],
    title="",
)

fig.update_geos(
    showcoastlines=False,                   # 해안선 제거 → 깔끔한 실루엣
    showland=True,
    landcolor="#D8DCF5",                    # 데이터 없는 국가도 연한 라벤더
    showocean=True,
    oceancolor="#FFFFFF",                   # 바다: 순백 (지도가 떠있는 효과)
    showlakes=False,
    showcountries=True,
    countrycolor="#FFFFFF",                 # 국경선: 흰색
    showframe=False,
    projection_type="natural earth",
    bgcolor="#FFFFFF",
)

fig.update_layout(
    height=460,
    margin=dict(l=0, r=10, t=0, b=0),
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    coloraxis_colorbar=dict(
        title=dict(text="위험도 점수", font=dict(size=11, color="#64748B")),
        thicknessmode="pixels",
        thickness=12,
        lenmode="fraction",
        len=0.55,
        x=1.01,
        tickvals=[0, 40, 70, 100],
        ticktext=["0 (없음)", "40 (중위험)", "70 (고위험)", "100"],
        tickfont=dict(size=11, color="#64748B"),
        bgcolor="rgba(0,0,0,0)",
        bordercolor="rgba(0,0,0,0)",
        outlinecolor="rgba(0,0,0,0)",
    ),
)

# 지도 클릭 이벤트 (선택 국가 저장)
clicked = st.plotly_chart(
    fig,
    use_container_width=True,
    on_select="rerun",
    key="world_map",
    config={"scrollZoom": False},
)

# 지도에서 클릭한 국가 처리
if clicked and clicked.get("selection") and clicked["selection"].get("points"):
    point = clicked["selection"]["points"][0]
    clicked_country = point.get("hovertext", "")
    if clicked_country:
        st.session_state["selected_country"] = clicked_country

# ──────────────────────────────────────────────
# 7. TOP10 랭킹 + 국가 세부정보 (하단 2열)
# ──────────────────────────────────────────────
col_ranking, col_detail = st.columns([1, 1.4], gap="large")

# ── 왼쪽: TOP10 위험 국가 랭킹 ──────────────────
with col_ranking:
    st.subheader("TOP 10 위험 국가")

    top10 = df_scored.head(10).copy()

    # COUNTRY TABLE 디자인 적용
    trows = ""
    for _, row in top10.iterrows():
        flag = FLAG_MAP.get(row["isoCode"], "🌐")
        score = row["riskScore"]
        disease = str(row.get("ovseaIcdKornNm", "") or "").strip()
        disease_short = (disease[:14] + "…") if len(disease) > 14 else (disease or "—")

        if score >= 70:
            score_color = "#DC2626"
        elif score >= 40:
            score_color = "#D97706"
        else:
            score_color = "#16A34A"

        if row["useYn"] == "Y":
            status_html = (
                "<span class='dsbadge dsbadge-danger'>"
                "<span class='dsbadge-dot' style='background:#DC2626'></span>활성</span>"
            )
        else:
            status_html = (
                "<span class='dsbadge dsbadge-neutral'>"
                "<span class='dsbadge-dot' style='background:#94A3B8'></span>종료</span>"
            )

        trows += (
            f"<tr>"
            f"<td style='padding:9px 12px;font-size:12px;color:#94A3B8;"
            f"font-family:DM Mono,monospace;font-weight:600;'>#{int(row['rank'])}</td>"
            f"<td style='padding:9px 12px;'>"
            f"<div class='ds-tc'><span class='ds-tc-flag'>{flag}</span>"
            f"<span class='ds-tc-name'>{row['ntnNm']}</span></div></td>"
            f"<td style='padding:9px 12px;font-size:12px;color:#64748B;'>{disease_short}</td>"
            f"<td style='padding:9px 12px;'>{status_html}</td>"
            f"<td style='padding:9px 12px;text-align:right;font-family:DM Mono,monospace;"
            f"font-size:13px;font-weight:700;color:{score_color};'>{score:.0f}</td>"
            f"</tr>"
        )

    st.markdown(
        "<table class='ds-table'>"
        "<thead><tr>"
        "<th style='width:32px;'>#</th>"
        "<th>국가</th>"
        "<th>주요 감염병</th>"
        "<th>상태</th>"
        "<th style='text-align:right;'>점수</th>"
        "</tr></thead>"
        "<tbody>" + trows + "</tbody>"
        "</table>",
        unsafe_allow_html=True,
    )

    # 국가 선택 드롭다운 (지도 클릭 대안)
    st.markdown("<br>", unsafe_allow_html=True)
    all_countries = df_scored["ntnNm"].tolist()
    default_idx = 0
    if "selected_country" in st.session_state:
        try:
            default_idx = all_countries.index(st.session_state["selected_country"])
        except ValueError:
            default_idx = 0

    selected = st.selectbox(
        "국가 선택 (세부정보 보기)",
        options=all_countries,
        index=default_idx,
        key="country_select",
    )
    st.session_state["selected_country"] = selected

# ── 오른쪽: 선택 국가 세부정보 ──────────────────
with col_detail:
    st.subheader("국가 세부정보")

    selected_country = st.session_state.get("selected_country", df_scored.iloc[0]["ntnNm"])
    country_row = df_scored[df_scored["ntnNm"] == selected_country]

    if not country_row.empty:
        row = country_row.iloc[0]
        score = row["riskScore"]

        # 위험도 배지
        if score >= 70:
            risk_badge = ("<span class='dsbadge dsbadge-danger'>"
                          "<span class='dsbadge-dot' style='background:#DC2626'></span>고위험</span>")
        elif score >= 40:
            risk_badge = ("<span class='dsbadge dsbadge-warning'>"
                          "<span class='dsbadge-dot' style='background:#F59E0B'></span>중위험</span>")
        else:
            risk_badge = ("<span class='dsbadge dsbadge-success'>"
                          "<span class='dsbadge-dot' style='background:#16A34A'></span>저위험</span>")

        active_badge = (
            "<span class='dsbadge dsbadge-danger'>"
            "<span class='dsbadge-dot' style='background:#DC2626'></span>현재 활성</span>"
            if row["useYn"] == "Y" else
            "<span class='dsbadge dsbadge-neutral'>"
            "<span class='dsbadge-dot' style='background:#94A3B8'></span>비활성</span>"
        )

        start_date = row["srvlncBgngYmd"].strftime("%Y.%m.%d") if pd.notna(row["srvlncBgngYmd"]) else "—"
        end_date_raw = row.get("srvlncEndYmd")
        end_date = end_date_raw.strftime("%Y.%m.%d") if pd.notna(end_date_raw) else "진행 중"
        duration = int(row.get("durationDays", 0))
        disease = str(row.get("ovseaIcdKornNm", "") or "").strip() or "—"
        flag = FLAG_MAP.get(row.get("isoCode", ""), "🌐")

        # ✅ 연결 문자열 방식 — 들여쓰기 버그 없음
        st.markdown(
            "<div class='card'>"
            f"<div style='font-size:1.2rem;font-weight:700;color:#1E293B;margin-bottom:3px;"
            f"font-family:Plus Jakarta Sans,sans-serif;'>{flag} {row['ntnNm']}</div>"
            f"<div style='font-size:11px;color:#94A3B8;font-family:DM Mono,monospace;"
            f"letter-spacing:0.06em;text-transform:uppercase;margin-bottom:16px;'>"
            f"RANK #{int(row['rank'])} · {row.get('isoCode','N/A')}</div>"
            "<table style='width:100%;border-collapse:collapse;'>"
            "<tr style='border-bottom:1px solid #F1F5F9;'>"
            "<td style='padding:9px 0;font-size:11px;color:#94A3B8;font-weight:600;"
            "text-transform:uppercase;letter-spacing:0.05em;width:38%;'>위험도</td>"
            f"<td style='padding:9px 0;'>{risk_badge} "
            f"<span style='font-family:DM Mono,monospace;font-size:12px;color:#64748B;margin-left:4px;'>{score:.1f}점</span></td>"
            "</tr>"
            "<tr style='border-bottom:1px solid #F1F5F9;'>"
            "<td style='padding:9px 0;font-size:11px;color:#94A3B8;font-weight:600;"
            "text-transform:uppercase;letter-spacing:0.05em;'>상태</td>"
            f"<td style='padding:9px 0;'>{active_badge}</td>"
            "</tr>"
            "<tr style='border-bottom:1px solid #F1F5F9;'>"
            "<td style='padding:9px 0;font-size:11px;color:#94A3B8;font-weight:600;"
            "text-transform:uppercase;letter-spacing:0.05em;'>감염병</td>"
            f"<td style='padding:9px 0;font-size:14px;color:#1E293B;font-weight:500;'>{disease}</td>"
            "</tr>"
            "<tr style='border-bottom:1px solid #F1F5F9;'>"
            "<td style='padding:9px 0;font-size:11px;color:#94A3B8;font-weight:600;"
            "text-transform:uppercase;letter-spacing:0.05em;'>지정 시작</td>"
            f"<td style='padding:9px 0;font-family:DM Mono,monospace;font-size:13px;'>{start_date}</td>"
            "</tr>"
            "<tr style='border-bottom:1px solid #F1F5F9;'>"
            "<td style='padding:9px 0;font-size:11px;color:#94A3B8;font-weight:600;"
            "text-transform:uppercase;letter-spacing:0.05em;'>종료일</td>"
            f"<td style='padding:9px 0;font-family:DM Mono,monospace;font-size:13px;'>{end_date}</td>"
            "</tr>"
            "<tr style='border-bottom:1px solid #F1F5F9;'>"
            "<td style='padding:9px 0;font-size:11px;color:#94A3B8;font-weight:600;"
            "text-transform:uppercase;letter-spacing:0.05em;'>지속 기간</td>"
            f"<td style='padding:9px 0;font-family:DM Mono,monospace;font-size:13px;'>{duration}일</td>"
            "</tr>"
            "<tr>"
            "<td style='padding:9px 0;font-size:11px;color:#94A3B8;font-weight:600;"
            "text-transform:uppercase;letter-spacing:0.05em;'>과거 이력</td>"
            f"<td style='padding:9px 0;font-family:DM Mono,monospace;font-size:13px;"
            f"font-weight:700;color:#4B6BDF;'>{int(row.get('historyCount',1))}회</td>"
            "</tr>"
            "</table>"
            "</div>",
            unsafe_allow_html=True,
        )

        # 점수 구성 분석 (user: 그대로 둬도 됨 → 버그만 수정)
        st.markdown(
            "<div class='card'>"
            "<p style='font-size:11px;color:#64748B;margin:0 0 10px 0;font-weight:600;"
            "text-transform:uppercase;letter-spacing:0.07em;'>점수 구성 분석</p>"
            "<div style='display:flex;gap:8px;'>"
            f"<div style='flex:1;text-align:center;background:#EEF2FF;border-radius:8px;padding:12px 6px;'>"
            f"<div style='font-size:20px;font-weight:500;color:#4B6BDF;"
            f"font-family:DM Mono,monospace;'>{int(row['activeScore'] * 50)}</div>"
            f"<div style='font-size:11px;color:#64748B;margin-top:3px;'>활성 (50%)</div>"
            f"</div>"
            f"<div style='flex:1;text-align:center;background:#EEF2FF;border-radius:8px;padding:12px 6px;'>"
            f"<div style='font-size:20px;font-weight:500;color:#4B6BDF;"
            f"font-family:DM Mono,monospace;'>{row['durationScore']*30:.1f}</div>"
            f"<div style='font-size:11px;color:#64748B;margin-top:3px;'>기간 (30%)</div>"
            f"</div>"
            f"<div style='flex:1;text-align:center;background:#EEF2FF;border-radius:8px;padding:12px 6px;'>"
            f"<div style='font-size:20px;font-weight:500;color:#4B6BDF;"
            f"font-family:DM Mono,monospace;'>{row['historyScore']*20:.1f}</div>"
            f"<div style='font-size:11px;color:#64748B;margin-top:3px;'>이력 (20%)</div>"
            f"</div>"
            f"<div style='flex:1;text-align:center;background:#4B6BDF;border-radius:8px;padding:12px 6px;'>"
            f"<div style='font-size:20px;font-weight:500;color:white;"
            f"font-family:DM Mono,monospace;'>{score:.1f}</div>"
            f"<div style='font-size:11px;color:#C7D2FE;'>합계</div>"
            f"</div>"
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

# ──────────────────────────────────────────────
# 8. 하단 안내
# ──────────────────────────────────────────────
st.divider()
st.caption(
    "📌 데이터 출처: 질병관리청 공공데이터 포털(data.go.kr) | "
    "검역관리지역은 「검역법」에 따라 지정됩니다. | "
    "본 대시보드는 교육 목적으로 제작되었습니다."
)
