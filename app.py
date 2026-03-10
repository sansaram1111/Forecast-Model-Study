import streamlit as st
import openpyxl
import pandas as pd

st.set_page_config(page_title="로또 건너뜀 분석", layout="wide")
st.title("🎱 로또 번호 건너뜀 분석")

@st.cache_data
def load_data():
    wb = openpyxl.load_workbook('AImodeling.xlsm', keep_vba=True, data_only=True)
    ws = wb['VaPat']

    lotto = []
    for row in range(11, ws.max_row + 1):
        round_num = ws.cell(row, 1).value
        if round_num is None:
            break
        nums = [ws.cell(row, col).value for col in range(2, 8)]
        nums = [n for n in nums if n is not None]
        if nums:
            lotto.append({'회차': int(round_num), '번호': nums})

    last_row = 11
    for row in range(11, ws.max_row + 1):
        if ws.cell(row, 1).value is not None:
            last_row = row

    numbers = list(range(1, 44))
    skip_rows = []

    for row in range(11, last_row + 2):
        round_num = ws.cell(row, 1).value
        row_data = {'회차': round_num if round_num else '현재'}
        for num_idx, number in enumerate(numbers):
            val = ws.cell(row, 55 + num_idx).value
            row_data[str(number)] = val  # None 그대로 유지
        vals = [row_data[str(n)] for n in numbers]
        if any(v is not None for v in vals):
            skip_rows.append(row_data)

    df = pd.DataFrame(skip_rows)
    return lotto, df, numbers

lotto, df_skip, numbers = load_data()

# 최근 당첨번호
st.subheader("📋 최근 10회차 당첨번호")
recent = lotto[-10:][::-1]
cols = st.columns(10)
for idx, row_data in enumerate(recent):
    with cols[idx]:
        st.markdown(f"**{row_data['회차']}회**")
        for n in sorted(row_data['번호']):
            color = "#FF6B6B" if n <= 10 else "#FFB347" if n <= 20 else "#7BC67E" if n <= 30 else "#6BB5FF" if n <= 40 else "#C67BFF"
            st.markdown(
                f'<span style="background:{color};color:white;padding:2px 7px;border-radius:50%;font-weight:bold;margin:1px;display:inline-block">{n}</span>',
                unsafe_allow_html=True
            )

st.divider()

# 건너뜀 히스토리
st.subheader(f"📊 건너뜀 히스토리 (기준: {lotto[-1]['회차']}회차)")

# 정렬 상태
if 'sort_mode' not in st.session_state:
    st.session_state.sort_mode = 'number'

col_btn1, col_btn2, _ = st.columns([1.2, 1.5, 5])
with col_btn1:
    if st.button("🔢 번호순", use_container_width=True):
        st.session_state.sort_mode = 'number'
        st.rerun()
with col_btn2:
    if st.button("⏳ 건너뜀순", use_container_width=True):
        st.session_state.sort_mode = 'skip'
        st.rerun()

# 마지막 행(현재 건너뜀) 분리
last_row_df = df_skip[df_skip['회차'] == '현재'].copy()
history_rows = df_skip[df_skip['회차'] != '현재'].copy()

# 열 순서 결정
if st.session_state.sort_mode == 'skip' and not last_row_df.empty:
    current_skips = {str(n): (last_row_df.iloc[0][str(n)] or 0) for n in numbers}
    sorted_nums = sorted(numbers, key=lambda n: current_skips[str(n)])
    col_order = ['회차'] + [str(n) for n in sorted_nums]
    st.caption("⏳ 건너뜀 적은 순 (최근 출현 → 오래된 순)")
else:
    col_order = ['회차'] + [str(n) for n in numbers]
    st.caption("🔢 번호순 정렬 (1 → 43)")

# None을 빈문자열로 변환해서 표시
def clean_df(df, cols):
    d = df[cols].copy()
    for c in cols[1:]:
        d[c] = d[c].apply(lambda x: '' if x is None else x)
    return d

# 현재 건너뜀 현황
if not last_row_df.empty:
    st.markdown("**🔴 현재 건너뜀 현황**")
    st.dataframe(clean_df(last_row_df, col_order), hide_index=True, use_container_width=True, height=60)
    st.markdown("---")

# 전체 히스토리
st.markdown("**📜 전체 회차별 건너뜀 기록**")
st.dataframe(clean_df(history_rows, col_order), hide_index=True, use_container_width=True, height=600)

st.caption(f"총 {len(lotto)}회차 데이터 | 숫자=건너뜀 횟수, 빈칸=해당 회차 당첨")
