import calendar
from datetime import date
import pandas as pd
import streamlit as st

# 달력 주 시작을 일요일(6)로 설정
calendar.setfirstweekday(calendar.SUNDAY)

st.set_page_config(page_title="게스트하우스 예약 현황", layout="wide")

st.title("🏡 게스트하우스 실시간 예약 캘린더")
st.caption("A방, B방의 3개월 예약 현황입니다. (일요일 시작 ~ 토요일 끝)")

SHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTRbWgk992yEqVGHMAtCXj7Yh4vOzGJF7szn062YNOGPrO1wwzO66KYjyvEvsQpcXRrocFyw44iIdpS/pub?output=csv"


@st.cache_data(ttl=60)
def load_reservations(url: str) -> pd.DataFrame:
    if not url or url.startswith("여기에_"):
        return pd.DataFrame(columns=["date", "room", "status"])
    df = pd.read_csv(url)
    expected_cols = {"date", "room", "status"}
    if not expected_cols.issubset(df.columns):
        return pd.DataFrame(columns=["date", "room", "status"])
    df["date"] = df["date"].astype(str).str.strip()
    df["room"] = df["room"].astype(str).str.strip()
    df["status"] = df["status"].astype(str).str.strip()
    return df


df = load_reservations(SHEET_CSV_URL)

# 오늘 기준 3개월 계산
today = date.today()
months_to_show = []
for i in range(3):
    m = today.month + i
    y = today.year + (m - 1) // 12
    m = (m - 1) % 12 + 1
    months_to_show.append((y, m))

st.markdown("---")

room_filter = st.radio(
    "🏠 조회할 객실",
    ["전체보기 (A방 & B방)", "A방만 보기", "B방만 보기"],
    horizontal=True,
)
if room_filter == "A방만 보기":
    target_rooms = ["A방"]
elif room_filter == "B방만 보기":
    target_rooms = ["B방"]
else:
    target_rooms = ["A방", "B방"]

day_headers = ["일", "월", "화", "수", "목", "금", "토"]

for y, m in months_to_show:
    st.markdown(f"### 🗓️ {y}년 {m}월")

    header_cols = st.columns(7)
    for idx, label in enumerate(day_headers):
        color = "#d9534f" if idx == 0 else ("#2b6cb0" if idx == 6 else "inherit")
        header_cols[idx].markdown(
            f"<div style='text-align:center; font-weight:700; color:{color};'>{label}</div>",
            unsafe_allow_html=True,
        )

    month_weeks = calendar.monthcalendar(y, m)
    for week in month_weeks:
        week_cols = st.columns(7)
        for idx, day in enumerate(week):
            with week_cols[idx]:
                if day == 0:
                    st.write("")
                    continue

                date_str = f"{y}-{m:02d}-{day:02d}"
                lines = []
                booked_count = 0

                for room in target_rooms:
                    matched = df[(df["date"] == date_str) & (df["room"] == room)]
                    is_booked = (
                        not matched.empty
                        and matched.iloc[-1]["status"] == "예약완료"
                    )
                    if is_booked:
                        booked_count += 1
                        lines.append(f"❌ {room}")
                    else:
                        lines.append(f"🟢 {room}")

                card_text = f"**{day}일**\n\n" + " / ".join(lines)
                if booked_count == len(target_rooms):
                    st.error(card_text)
                elif booked_count > 0:
                    st.warning(card_text)
                else:
                    st.success(card_text)

    st.markdown("---")

st.info("💡 예약 현황은 실시간으로 변동될 수 있습니다. 예약 및 문의는 관리사무소(061-281-1731)로 연락주세요!")