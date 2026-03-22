# score.py
# 국가별 검역 위험도 점수를 계산하는 파일입니다.
# 공식: 위험도 = (활성 지정 여부 × 50) + (지속 기간 × 30) + (과거 지정 횟수 × 20)

import pandas as pd
from datetime import date

# 국가명(한글) → ISO 3166-1 alpha-3 코드 매핑
# Plotly 세계 지도는 ISO alpha-3 코드를 사용합니다.
ISO_MAP = {
    "나이지리아": "NGA",
    "콩고민주공화국": "COD",
    "콩고공화국": "COG",
    "멕시코": "MEX",
    "브라질": "BRA",
    "인도": "IND",
    "파키스탄": "PAK",
    "방글라데시": "BGD",
    "이디오피아": "ETH",
    "에티오피아": "ETH",
    "케냐": "KEN",
    "우간다": "UGA",
    "탄자니아": "TZA",
    "잠비아": "ZMB",
    "짐바브웨": "ZWE",
    "모잠비크": "MOZ",
    "앙골라": "AGO",
    "카메룬": "CMR",
    "가나": "GHA",
    "코트디부아르": "CIV",
    "기니": "GIN",
    "시에라리온": "SLE",
    "라이베리아": "LBR",
    "말리": "MLI",
    "부르키나파소": "BFA",
    "니제르": "NER",
    "차드": "TCD",
    "수단": "SDN",
    "남수단": "SSD",
    "소말리아": "SOM",
    "에리트레아": "ERI",
    "지부티": "DJI",
    "르완다": "RWA",
    "부룬디": "BDI",
    "중앙아프리카공화국": "CAF",
    "가봉": "GAB",
    "적도기니": "GNQ",
    "상투메프린시페": "STP",
    "카보베르데": "CPV",
    "감비아": "GMB",
    "기니비사우": "GNB",
    "세네갈": "SEN",
    "모리타니": "MRT",
    "말라위": "MWI",
    "레소토": "LSO",
    "에스와티니": "SWZ",
    "보츠와나": "BWA",
    "나미비아": "NAM",
    "남아프리카공화국": "ZAF",
    "마다가스카르": "MDG",
    "코모로": "COM",
    "모리셔스": "MUS",
    "인도네시아": "IDN",
    "필리핀": "PHL",
    "베트남": "VNM",
    "태국": "THA",
    "미얀마": "MMR",
    "캄보디아": "KHM",
    "라오스": "LAO",
    "말레이시아": "MYS",
    "싱가포르": "SGP",
    "브루나이": "BRN",
    "티모르레스테": "TLS",
    "파푸아뉴기니": "PNG",
    "솔로몬제도": "SLB",
    "바누아투": "VUT",
    "피지": "FJI",
    "중국": "CHN",
    "일본": "JPN",
    "대만": "TWN",
    "몽골": "MNG",
    "북한": "PRK",
    "한국": "KOR",
    "러시아": "RUS",
    "우크라이나": "UKR",
    "벨라루스": "BLR",
    "폴란드": "POL",
    "독일": "DEU",
    "프랑스": "FRA",
    "영국": "GBR",
    "이탈리아": "ITA",
    "스페인": "ESP",
    "포르투갈": "PRT",
    "그리스": "GRC",
    "터키": "TUR",
    "이란": "IRN",
    "이라크": "IRQ",
    "시리아": "SYR",
    "레바논": "LBN",
    "요르단": "JOR",
    "이스라엘": "ISR",
    "팔레스타인": "PSE",
    "사우디아라비아": "SAU",
    "예멘": "YEM",
    "오만": "OMN",
    "아랍에미리트": "ARE",
    "카타르": "QAT",
    "쿠웨이트": "KWT",
    "바레인": "BHR",
    "아프가니스탄": "AFG",
    "카자흐스탄": "KAZ",
    "우즈베키스탄": "UZB",
    "투르크메니스탄": "TKM",
    "타지키스탄": "TJK",
    "키르기스스탄": "KGZ",
    "아르메니아": "ARM",
    "아제르바이잔": "AZE",
    "조지아": "GEO",
    "이집트": "EGY",
    "리비아": "LBY",
    "튀니지": "TUN",
    "알제리": "DZA",
    "모로코": "MAR",
    "미국": "USA",
    "캐나다": "CAN",
    "과테말라": "GTM",
    "온두라스": "HND",
    "엘살바도르": "SLV",
    "니카라과": "NIC",
    "코스타리카": "CRI",
    "파나마": "PAN",
    "쿠바": "CUB",
    "아이티": "HTI",
    "도미니카공화국": "DOM",
    "자메이카": "JAM",
    "콜롬비아": "COL",
    "베네수엘라": "VEN",
    "에콰도르": "ECU",
    "페루": "PER",
    "볼리비아": "BOL",
    "칠레": "CHL",
    "아르헨티나": "ARG",
    "파라과이": "PRY",
    "우루과이": "URY",
    "수리남": "SUR",
    "가이아나": "GUY",
    "트리니다드토바고": "TTO",
    "오스트레일리아": "AUS",
    "호주": "AUS",
    "뉴질랜드": "NZL",
    "스리랑카": "LKA",
    "네팔": "NPL",
    "부탄": "BTN",
    "몰디브": "MDV",
}


def get_iso_code(country_name: str) -> str:
    """
    한글 국가명을 ISO alpha-3 코드로 변환합니다.
    매핑 테이블에 없으면 빈 문자열을 반환합니다.
    """
    return ISO_MAP.get(country_name, "")


def calculate_scores(df: pd.DataFrame) -> pd.DataFrame:
    """
    국가별 위험도 점수를 계산합니다.

    입력: api.py의 to_dataframe()이 반환한 DataFrame
    출력: 국가별 점수가 추가된 DataFrame (국가 1행 = 1점수)

    점수 공식:
      위험도 = (활성 지정 여부 × 50) + (지속 기간 점수 × 30) + (과거 지정 횟수 점수 × 20)
    """
    if df.empty:
        return pd.DataFrame()

    today = pd.Timestamp(date.today())

    # ── 1. 국가별 전체 기록 수 집계 (과거 이력) ──────────────────
    history_count = df.groupby("ntnNm").size().reset_index(name="historyCount")

    # ── 2. 가장 최신 레코드만 남기기 (지도/랭킹 표시용) ──────────
    # 같은 국가가 여러 행일 수 있어서, 가장 최근 지정 시작일 기준으로 1행만 유지
    df_sorted = df.sort_values("srvlncBgngYmd", ascending=False)
    df_latest = df_sorted.drop_duplicates(subset="ntnNm", keep="first").copy()

    # ── 3. 과거 이력 수 병합 ─────────────────────────────────────
    df_latest = df_latest.merge(history_count, on="ntnNm", how="left")

    # ── 4. 활성 지정 여부 점수 (0 또는 1) ────────────────────────
    df_latest["activeScore"] = (df_latest["useYn"] == "Y").astype(int)

    # ── 5. 지속 기간 점수 (0.0 ~ 1.0) ────────────────────────────
    # (오늘 - 지정 시작일) / 365일, 최대 1.0으로 제한
    df_latest["durationDays"] = (today - df_latest["srvlncBgngYmd"]).dt.days.fillna(0)
    df_latest["durationScore"] = (df_latest["durationDays"] / 365).clip(upper=1.0)

    # ── 6. 과거 이력 점수 정규화 (0.0 ~ 1.0) ─────────────────────
    max_history = df_latest["historyCount"].max()
    if max_history > 0:
        df_latest["historyScore"] = df_latest["historyCount"] / max_history
    else:
        df_latest["historyScore"] = 0.0

    # ── 7. 최종 위험도 점수 계산 (0 ~ 100) ───────────────────────
    df_latest["riskScore"] = (
        df_latest["activeScore"] * 50
        + df_latest["durationScore"] * 30
        + df_latest["historyScore"] * 20
    ).round(1)

    # ── 8. ISO 코드 추가 (Plotly 지도에 필요) ─────────────────────
    df_latest["isoCode"] = df_latest["ntnNm"].apply(get_iso_code)

    # ── 9. 점수 높은 순으로 정렬 ─────────────────────────────────
    df_latest = df_latest.sort_values("riskScore", ascending=False).reset_index(drop=True)
    df_latest["rank"] = df_latest.index + 1

    return df_latest
