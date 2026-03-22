# api.py
# data.go.kr 검역관리지역정보 API를 호출해서 데이터를 가져오는 파일입니다.

import requests
import streamlit as st
import pandas as pd

# API 기본 주소
API_URL = "https://apis.data.go.kr/1790387/QuarantineRegion/NationDisease"


@st.cache_data(ttl=3600)  # 1시간 동안 캐시 (같은 데이터를 반복 요청하지 않기 위해)
def get_all_records(service_key: str) -> list[dict]:
    """
    검역관리지역 API에서 모든 데이터를 가져옵니다.
    - resType=2 : JSON 형식 응답
    - 페이지네이션: 한 번에 100개씩 요청하며 데이터가 없을 때까지 반복
    - 반환값: 레코드(딕셔너리) 리스트
    """
    all_records = []
    page = 1
    num_per_page = 100  # 한 번에 가져올 항목 수

    while True:
        params = {
            "serviceKey": service_key,
            "resType": "2",        # 2 = JSON 형식 (1 = XML)
            "pageNo": page,
            "numOfRows": num_per_page,
        }

        try:
            response = requests.get(API_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"API 호출 오류: {e}")
            break
        except ValueError:
            st.error("API 응답을 JSON으로 파싱하지 못했습니다.")
            break

        # 에러 코드 확인 (response → header 구조)
        header = data.get("response", {}).get("header", {})
        result_code = header.get("resultCode", "")
        if result_code != "00":
            st.error(f"API 오류 ({result_code}): {header.get('resultMsg', '')}")
            break

        # response → body → items → item 파싱
        try:
            body = data.get("response", {}).get("body", {})
            items = body.get("items", {})

            if not items:
                break

            item_list = items.get("item", [])

            # 단일 항목일 때는 딕셔너리로 반환됨 → 리스트로 감싸기
            if isinstance(item_list, dict):
                item_list = [item_list]

            if not item_list:
                break

            all_records.extend(item_list)

            # 마지막 페이지 확인
            total_count = int(body.get("totalCount", 0))
            if page * num_per_page >= total_count:
                break

            page += 1

        except (KeyError, TypeError) as e:
            st.error(f"API 응답 형식 오류: {e}")
            break

    return all_records


def to_dataframe(records: list[dict]) -> pd.DataFrame:
    """
    API에서 받은 레코드 리스트를 pandas DataFrame으로 변환합니다.
    - 날짜 형식: YYYY-MM-DD (예: 2024-09-02)
    - 반환값: pandas DataFrame
    """
    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    # "00", "MI", "OTHER" 같은 코드값 국가명 제거 (실제 국가명만 유지)
    if "ntnNm" in df.columns:
        df = df[~df["ntnNm"].isin(["00", "MI", "OTHER", ""])]
        df = df[df["ntnNm"].notna()]

    # 날짜 컬럼을 datetime 형식으로 변환 (계산에 필요)
    for col in ["srvlncBgngYmd", "srvlncEndYmd"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], format="%Y-%m-%d", errors="coerce")

    return df
