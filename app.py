import streamlit as st
import pandas as pd
from datetime import datetime, date
import calendar

# 1. 페이지 설정
st.set_page_config(page_title="게스트하우스 예약 현황", layout="wide")

st.title("🏡 게스트하우스 실시간 예약 캘린더")
st.caption("구글 스프레드시트와 연동된 실시간 3개월 예약 현황 안내 페이지입니다.")

# 2. 구글 스프레드시트 연동 (웹에 게시된 CSV 링크 활용)
# [파일] -> [공유] -> [웹에 게시] 에서 형식을 '쉼표로 분리된 값(.csv)'으로 게시한 뒤 링크를 아래에 넣으시면 됩니다.
# 테스트를 위해 우선 기본 샘플 데이터 구조를 연동하도록 구성했습니다.

@st.cache_data(ttl=60) # 1분마다 데이터 새로고침
def load_data():
    # 여기에 구글 시트 CSV 링크를 넣으면 자동으로 연동됩니다.
    # 예시 링크: "https://docs.google.com/spreadsheets/d/시트ID/export?format=csv"
    sheet_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTRbWgk992yEqVGHMAtCXj7Yh4vOzGJF7szn062YNOGPrO1wwzO66KYjyvEvsQpcXRrocFyw44iIdpS/pub?gid=0&single=true&output=csv"
    
    try:
        df = pd.read_csv(sheet_url)
        return df
    except:
        # 링크가 아직 없을 때 보여줄 기본 샘플 데이터
        sample_data = [
            {"date": "2026-10-16", "room": "A방", "status": "예약완료"},
            {"date": "2026-10-16", "room": "B방", "status": "예약완료"},
            {"date": "2026-10-17", "room": "A방", "status": "예약완료"},
            {"date": "2026-10-17", "room": "B방", "status": "예약가능"},
            {"date": "2026-10-18", "room": "A방", "status": "예약가능"},
            {"date": "2026-10-18", "room": "B방", "status": "예약완료"},
        ]
        return pd.DataFrame(sample_data)

df = load_data()

# 3. 3개월치 달력 계산
today = date.today()
current_year = today.year
current_month = today.month

months_to_show = []
for i in range(3):
    m = current_month + i
    y = current_year
    if m > 12:
        m -= 12
        y += 1
    months_to_show.append((y, m))

st.markdown("---")

# 4. 방 필터
room_filter = st.radio("🏠 조회할 객실을 선택하세요", ["전체보기 (A방 & B방)", "A방만 보기", "B방만 보기"], horizontal=True)

target_rooms = ["A방", "B방"]
if room_filter == "A방만 보기":
    target_rooms = ["A방"]
elif room_filter == "B방만 보기":
    target_rooms = ["B방"]

# 5. 월별 달력 그리기
for y, m in months_to_show:
    st.markdown(f"### 🗓️ {y}년 {m}월 예약 현황")
    
    cal = calendar.monthcalendar(y, m)
    
    cols = st.columns(7)
    days_name = ["월", "화", "수", "목", "금", "토", "일"]
    for idx, d_name in enumerate(days_name):
        with cols[idx]:
            if idx == 5:
                st.markdown(f"<p style='text-align: center; color: blue; font-weight: bold;'>{d_name}</p>", unsafe_allow_html=True)
            elif idx == 6:
                st.markdown(f"<p style='text-align: center; color: red; font-weight: bold;'>{d_name}</p>", unsafe_allow_html=True)
            else:
                st.markdown(f"<p style='text-align: center; font-weight: bold;'>{d_name}</p>", unsafe_allow_html=True)

    for week in cal:
        cols = st.columns(7)
        for idx, day in enumerate(week):
            with cols[idx]:
                if day == 0:
                    st.write("")
                else:
                    date_str = f"{y}-{m:02d}-{day:02d}"
                    
                    status_lines = []
                    for room in target_rooms:
                        match = df[(df["date"] == date_str) & (df["room"] == room)]
                        if not match.empty and str(match.iloc[0]["status"]).strip() == "예약완료":
                            status_lines.append(f"❌ {room}")
                        else:
                            status_lines.append(f"🟢 {room}")
                    
                    if all("❌" in line for line in status_lines):
                        st.error(f"{day}일\n" + " / ".join(status_lines))
                    elif any("❌" in line for line in status_lines):
                        st.warning(f"{day}일\n" + " / ".join(status_lines))
                    else:
                        st.success(f"{day}일\n" + " / ".join(status_lines))

    st.markdown("---")

st.info("💡 예약 현황은 실시간으로 변동될 수 있습니다. 예약 및 문의는 관리사무소(061-281-1731)로 연락주세요!")