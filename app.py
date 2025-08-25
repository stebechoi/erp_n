import os
import pandas as pd
import streamlit as st
from datetime import datetime
from matplotlib import font_manager, rc

from utils.aws_handler import load_csv_from_s3
from utils.plot_utils import plot_sales_comparison

# 한글 폰트 설정
font_path = os.path.join(os.path.dirname(__file__), "NanumGothic.ttf")
font_manager.fontManager.addfont(font_path)
rc("font", family=font_manager.FontProperties(fname=font_path).get_name())
st.set_page_config(page_title="매출 데이터 조회", layout="wide")

# S3 파일 경로 매핑
file_keys = {
    "550": (st.secrets["files"]["550_primary"], st.secrets["files"]["550_secondary"]),
    "콩국물": (st.secrets["files"]["soup_primary"], st.secrets["files"]["soup_secondary"]),
}

# Streamlit UI
st.title("매출 데이터 조회")
st.write("날짜를 선택하면 해당 주차와 요일에 따른 평균 매출수량을 확인할 수 있습니다.")

selected_file = st.selectbox("제품을 선택하세요", list(file_keys.keys()))
selected_date = st.date_input("날짜를 선택하세요", datetime.now())
week_number = selected_date.isocalendar()[1]
weekday_number = selected_date.weekday()
weekday_korean = ["월", "화", "수", "목", "금", "토", "일"][weekday_number]

# 데이터 불러오기
file_key_primary, file_key_secondary = file_keys[selected_file]
df = load_csv_from_s3(file_key_primary)
df_2 = load_csv_from_s3(file_key_secondary)

# 선택한 날짜 데이터 필터링
filtered_data = df[(df["week"] == week_number) & (df["weekday"] == weekday_number)]
if not filtered_data.empty:
    avg_sales = filtered_data["평균매출수량"].values[0]
    st.markdown(f"""
    선택한 {week_number}주차, {weekday_korean}요일의 평균 매출수량은
    <span style='font-size:25px; font-weight:bold;'>{avg_sales}</span>입니다.
    """, unsafe_allow_html=True)
else:
    st.warning("선택한 날짜에 대한 데이터가 없습니다.")

# 주변 5일 데이터 계산
def get_surrounding_weeks_and_days(week, weekday, days=5):
    dates = []
    for offset in range(-days, days + 1):
        new_week = week
        new_weekday = weekday + offset
        if new_weekday < 0:
            new_week -= 1
            new_weekday += 7
        elif new_weekday > 6:
            new_week += 1
            new_weekday -= 7
        dates.append((new_week, new_weekday))
    return dates

surrounding_dates = get_surrounding_weeks_and_days(week_number, weekday_number)
filtered_range = df[df[["week", "weekday"]].apply(tuple, axis=1).isin(surrounding_dates)].copy()
filtered_range_2 = df_2[df_2[["week", "weekday"]].apply(tuple, axis=1).isin(surrounding_dates)].copy()

if not filtered_range.empty:
    filtered_range["주차-요일"] = filtered_range["week"].astype(str) + "-" + filtered_range["weekday"].astype(str)
    filtered_range_2["주차-요일"] = filtered_range_2["week"].astype(str) + "-" + filtered_range_2["weekday"].astype(str)

    selected_date_str = f"{week_number}-{weekday_number}"
    plt = plot_sales_comparison(filtered_range, filtered_range_2, selected_date_str, selected_date)
    st.pyplot(plt)
else:
    st.warning("선택한 날짜 전후 5일간의 데이터가 없습니다.")