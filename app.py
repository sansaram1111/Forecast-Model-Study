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
    current_skips = {}

    # 파이썬으로 직접 건너뜀 계산 (엑셀 데이터 의존 안함)
    for number in numbers:
        last_win = None
        for i, r in enumerate(lotto):
            if number in r['번호']:
                last_win = i
        current_skips[number] = len(lotto) - last_win - 1 if last_win is not None else len(lotto)

    # 회차별 건너뜀 히스토리
    for i, r in enumerate(lotto):
        row_data = {'회차': r['회차']}
        for number in numbers:
            # 이 회차에 당첨된 번호면 0, 아니면 빈칸
            if number in r['번호']:
                row_data[str(number)] = 0
            else:
                row_data[str(number)] = ''
        skip_rows.append(row_data)

    # 현재 건너뜀 행 추가
    current_row = {'회차': '현재'}
    for number in numbers:
        current_row[str(number)] = current_skips[number]
    skip_rows.append(current_row)

    df = pd.DataFrame(skip_rows)
    return lotto, df, numbers, current_skips

lotto, df_skip, numbers, current_skips = load_data()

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
    st.session_state['sort_mode'] = 'number'

col_btn1, col_btn2, _ = st.columns([1, 1, 6])
with col_btn1:
    if st.button("🔢 번호순", use_container_width=True):
        st.session_state['sort_mode'] = 'number'
        st.rerun()
with col_btn2:
    if st.button("⏳ 건너뜀순", use_container_width=True):
        st.session_state['sort_mode'] = 'skip'
        st.rerun()

# 열 순서 결정
if st.session_state['sort_mode'] == 'skip':
    sorted_nums = sorted(numbers, key=lambda n: current_skips[n])
    col_order = ['회차'] + [str(n) for n in sorted_nums]
    st.caption("⏳ 건너뜀 적은 순 (최근 출현 → 오래된 순)")
else:
    col_order = ['회차'] + [str(n) for n in numbers]
    st.caption("🔢 번호순 정렬 (1 → 43)")

# 현재 건너뜀 현황
last_row_df = df_skip[df_skip['회차'] == '현재']
history_rows = df_skip[df_skip['회차'] != '현재']

st.markdown("**🔴 현재 건너뜀 현황**")
st.dataframe(last_row_df[col_order], hide_index=True, use_container_width=True, height=60)
st.markdown("---")

# 전체 히스토리 - 당첨(0)만 표시, 나머지 빈칸
st.markdown("**📜 전체 회차별 건너뜀 기록**")
st.dataframe(
    history_rows[col_order],
    hide_index=True,
    use_container_width=True,
    height=600,
    column_config={str(n): st.column_config.NumberColumn(str(n), width="small") for n in numbers}
)

st.caption(f"총 {len(lotto)}회차 데이터 | 0=해당 회차 당첨, 빈칸=미당첨")
