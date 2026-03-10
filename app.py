import streamlit as st
import openpyxl
import pandas as pd

st.set_page_config(page_title="로또 건너뜀 분석", layout="wide")
st.title("🎱 로또 번호 건너뜀 분석")

# =============================================
# 데이터 로드
# =============================================
@st.cache_data
def load_data():
    wb = openpyxl.load_workbook('AImodeling.xlsm', keep_vba=True, data_only=True)
    ws = wb['VaPat']

    # 당첨번호 수집 (A=회차, B~G=번호)
    lotto = []
    for row in range(11, ws.max_row + 1):
        round_num = ws.cell(row, 1).value
        if round_num is None:
            break
        nums = [ws.cell(row, col).value for col in range(2, 8)]
        nums = [n for n in nums if n is not None]
        if nums:
            lotto.append({'회차': int(round_num), '번호': nums})

    # 건너뜀 계산 (1~43번)
    numbers = list(range(1, 44))
    skip_data = {}

    for number in numbers:
        last_win = None
        for i, row_data in enumerate(lotto):
            if number in row_data['번호']:
                last_win = i

        if last_win is None:
            current_skip = len(lotto)
        else:
            current_skip = len(lotto) - last_win - 1

        skip_data[number] = current_skip

    return lotto, skip_data

lotto, skip_data = load_data()

# =============================================
# 최근 당첨번호 표시
# =============================================
st.subheader("📋 최근 10회차 당첨번호")

recent = lotto[-10:][::-1]  # 최근 10개 역순
cols = st.columns(10)
for idx, row_data in enumerate(recent):
    with cols[idx]:
        st.markdown(f"**{row_data['회차']}회**")
        for n in sorted(row_data['번호']):
            color = "#FF6B6B" if n <= 10 else "#FFB347" if n <= 20 else "#7BC67E" if n <= 30 else "#6BB5FF" if n <= 40 else "#C67BFF"
            st.markdown(
                f'<span style="background:{color};color:white;padding:2px 6px;border-radius:50%;font-weight:bold;margin:1px;display:inline-block">{n}</span>',
                unsafe_allow_html=True
            )

st.divider()

# =============================================
# 건너뜀 현황 표
# =============================================
st.subheader(f"📊 현재 건너뜀 현황 (기준: {lotto[-1]['회차']}회차)")

# 데이터프레임 만들기
df = pd.DataFrame([
    {'번호': num, '현재 건너뜀': skip_data[num]}
    for num in range(1, 44)
])

# 버튼으로 정렬 전환
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 번호순 정렬 (1 → 43)")
    df_num_order = df.sort_values('번호').reset_index(drop=True)
    df_num_order.index += 1

    # 건너뜀 숫자에 따라 색상
    def color_skip(val):
        if val >= 20:
            return 'background-color: #FF6B6B; color: white'
        elif val >= 10:
            return 'background-color: #FFB347'
        elif val == 0:
            return 'background-color: #7BC67E; color: white'
        return ''

    st.dataframe(
        df_num_order.style.applymap(color_skip, subset=['현재 건너뜀']),
        height=600,
        use_container_width=True
    )

with col2:
    st.markdown("#### 건너뜀 적은 순 (최근 출현 → 오래된 순)")
    df_skip_order = df.sort_values('현재 건너뜀').reset_index(drop=True)
    df_skip_order.index += 1

    st.dataframe(
        df_skip_order.style.applymap(color_skip, subset=['현재 건너뜀']),
        height=600,
        use_container_width=True
    )

st.divider()

# =============================================
# 특정 번호 히스토리
# =============================================
st.subheader("🔍 번호별 출현 히스토리")

selected_num = st.selectbox("번호 선택", list(range(1, 44)))

history = []
for row_data in lotto:
    if selected_num in row_data['번호']:
        history.append(row_data['회차'])

if history:
    # 건너뜀 간격 계산
    intervals = []
    for i in range(1, len(history)):
        intervals.append(history[i] - history[i-1] - 1)

    st.markdown(f"**{selected_num}번** 총 출현: **{len(history)}회** | 현재 건너뜀: **{skip_data[selected_num]}회**")
    st.markdown(f"마지막 출현: **{history[-1]}회차**")

    if intervals:
        avg_interval = sum(intervals) / len(intervals)
        max_interval = max(intervals)
        st.markdown(f"평균 건너뜀: **{avg_interval:.1f}** | 최대 건너뜀: **{max_interval}**")

    # 최근 20회 출현 히스토리
    st.markdown("**최근 출현 회차 (최신순):**")
    recent_history = history[-20:][::-1]
    st.write(recent_history)
else:
    st.write("출현 기록 없음")

st.caption(f"총 {len(lotto)}회차 데이터 기준")
