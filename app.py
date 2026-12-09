import streamlit as st
from omok_utils import *

st.set_page_config(page_title='오목', layout='wide')   # 15칸 // 넓은 화면

# 휴대폰처럼 좁은 화면에서도 15칸을 한 줄에 놓기
# [AI 활용 - 코드 작성]
# PC에서 오목판 칸이 직사각형으로 보이는 문제를 Claude에게 질문함.
# 칸이 15개인 줄만(:has) 골라 폭을 560px로 줄이고 버튼을 정사각형(aspect-ratio)으로 만드는 CSS를 받아 추가함.
# 1차 적용 후 칸이 너무 작아서, AI 답변의 gap: 2px를 추가해 칸 사이 간격을 줄임.
# 2차 적용 후 판이 세로로 길어서 margin으로 줄 간격을 당겨 봤지만 효과가 없었음.
# Claude에게 다시 질문 → 오목판을 st.container(key='board')로 묶고 그 상자 안의 줄 간격(gap)만 줄임.
st.markdown('''
<style>
@media (max-width: 640px) {
  div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 2px !important; }
  div[data-testid="stHorizontalBlock"] > div { min-width: 0 !important; flex: 1 1 0 !important; width: auto !important; }
  div[data-testid="stHorizontalBlock"] button { padding: 0 !important; min-height: 1.6rem !important; }
  div[data-testid="stVerticalBlock"] { gap: 3px !important; }
}
/* PC에서도 오목판 칸을 정사각형으로 (칸이 15개인 줄만) */
div[data-testid="stHorizontalBlock"]:has(> div:nth-child(15)) {
  max-width: 560px !important;
  margin: 0 auto !important;
    gap: 2px !important;
}
div[data-testid="stHorizontalBlock"]:has(> div:nth-child(15)) button {
  aspect-ratio: 1 / 1 !important;
  min-height: 0 !important;
  height: auto !important;
  padding: 0 !important;
}
/* 오목판 줄끼리 세로 간격 줄이기 (key='board' 상자 안에서만) */
.st-key-board {
  gap: 2px !important;
}
</style>
''', unsafe_allow_html=True)

MARK = {BLACK: '⚫', WHITE: '⚪', EMPTY: '　'}         # 판 글자 → 버튼에 보일 모양


def new_game(first):                 # 새 판 : 먼저 둘 돌을 받아 시작
    st.session_state.board = make_board()
    st.session_state.stone = first
    st.session_state.result = ''     # '' 진행 중 / '흑' / '백' / '무승부'
    st.session_state.msg = ''        # 3-3 경고 문구
    st.session_state.history = []    # 둔 순서 기록 (마지막 수 표시용)  
    st.session_state.page = 'play'


def go_start():                      # [새 게임] : 순서 선택 화면으로
    st.session_state.page = 'start'


def go_home():                       # [처음으로 돌아가기] : 전적도 0부터
    st.session_state.wins = {BLACK: 0, WHITE: 0}
    st.session_state.page = 'start'


def undo():                          # [무르기] : 마지막 한 수 되돌리기
    board = st.session_state.board
    history = st.session_state.history
    # [AI 활용 - 오류 수정]
    # 무르기 후 차례가 그대로 남는 문제를 Claude에게 질문함.
    # 돌을 되돌릴 때 차례도 한 번 되돌려야 한다는 답을 듣고 적용함.
    # 차례 바꾸기는 AI가 쓴 조건식 대신 블록 9 next_turn()을 사용함.
    if not history:                  # 무를 수가 없으면 그냥 종료 (AI 제안)
        return
    r, c = history.pop()             # 마지막 수 꺼내기
    board[r][c] = EMPTY              # 그 칸 비우기
    st.session_state.stone = next_turn(st.session_state.stone)   # 차례 되돌리기
    st.session_state.msg = ''


if 'page' not in st.session_state:   # 처음 접속했을 때만
    go_home()

st.title('⚫ 오목 ⚪')

# 시작 화면 : 흑 · 백 중 먼저 둘 돌 고르기
if st.session_state.page == 'start':
    first = st.radio('먼저 둘 돌을 고르세요', [BLACK, WHITE], horizontal=True)
    if st.button('게임 시작', type='primary'):
        new_game(first)
        st.rerun()

# 게임 화면 : 버튼 판 · 판정
else:
    board = st.session_state.board
    done = st.session_state.result != ''

    if not done:
        st.write(f'**{MARK[st.session_state.stone]} {st.session_state.stone} 차례**입니다.')
    if st.session_state.msg:
        st.warning(st.session_state.msg)

    history = st.session_state.history
    # [AI 활용 - 오류 수정]
    # 게임 시작 직후 history가 비어 있어 history[-1]에서 IndexError가 남.
    # Claude에게 질문 → 리스트가 비어 있는지 먼저 확인하는 조건문을 추가함.
    if history:
        last = history[-1]                          # 둔 수가 있을 때만 마지막 수
    else:
        last = None                                 # 아직 둔 수가 없음

    with st.container(key='board'):          # 오목판만 묶는 상자 (CSS용 이름표)
        for r in range(SIZE):
            cols = st.columns(SIZE, gap='small')
            for c in range(SIZE):
                kind = 'secondary'                      # 흰 버튼
                if (r, c) == last:
                    kind = 'primary'                    # 마지막 수는 빨간 버튼
                ban = not done and is_forbidden(board, r, c, st.session_state.stone)
                label = MARK[board[r][c]]
                if ban:
                    label = '❌'                         # 금지 자리는 ❌
                clicked = cols[c].button(label, key=f'{r}-{c}', type=kind, disabled=ban,
                                        use_container_width=True)
                
                if clicked and not done and board[r][c] == EMPTY:
                    stone = st.session_state.stone
                    board[r][c] = stone
                    history.append((r, c))               # 둔 순서 기록
                    st.session_state.msg = ''
                    if is_win(board, r, c):
                        st.session_state.result = stone
                        st.session_state.wins[stone] += 1
                    elif stone == BLACK and is_overline(board, r, c):
                        board[r][c] = EMPTY          # 흑 장목이면 되돌리기
                        history.pop()
                        st.session_state.msg = '흑은 장목(6개 이상) 금지입니다. 다른 곳에 두세요.'
                    # [AI 활용 - 오류 분석]
                    # 백도 3-3 금지에 걸리는 문제를 Claude에게 질문함.
                    # 3-3 줄에 stone == BLACK 조건이 빠진 것이 원인이라는 답을 받아 추가함.
                    # 판정 순서(승리 → 흑 장목 → 흑 3-3 → 무승부 → 차례)는 맞다고 확인함.
                    elif stone == BLACK and is_double_three(board, r, c):
                        board[r][c] = EMPTY
                        history.pop()                    # 금지 수 기록도 지우기          # 3-3이면 되돌리기
                        st.session_state.msg = '3-3 금지 자리입니다. 다른 곳에 두세요.'
                    elif is_full(board):
                        st.session_state.result = '무승부'
                    else:
                        st.session_state.stone = next_turn(stone)
                    st.rerun()

    # 결과
    if st.session_state.result == '무승부':
        st.info('무승부입니다.')
    elif done:
        st.success(f'{st.session_state.result}이 이겼습니다!')

    c1, c2, c3 = st.columns(3)
    c1.button('무르기', on_click=undo, disabled=done or not history,
              use_container_width=True)
    c2.button('새 게임', on_click=go_start, use_container_width=True)
    c3.button('처음으로 돌아가기', on_click=go_home, use_container_width=True)

# 전적 · 게임 규칙 (항상 아래에)
wins = st.session_state.wins
st.subheader(f'전적 : 흑 {wins[BLACK]}승, 백 {wins[WHITE]}승')
st.markdown('''
**게임 규칙**
- 15×15 판에 흑과 백이 번갈아 한 개씩 돌을 놓는다.
- 흑 : 가로 · 세로 · 대각선으로 **정확히 5개**를 이으면 승리한다.
- 백 : 가로 · 세로 · 대각선으로 **5개 이상**을 이으면 승리한다.
- 흑만 **3-3 금지** : 한 번에 열린 3을 두 줄 만드는 자리에는 둘 수 없다.
- 흑만 **장목 금지** : 6개 이상 이어지는 자리에는 둘 수 없다.
- 백은 3-3과 장목(6목 이상)이 모두 허용된다.- [새 게임] : 전적은 그대로, 먼저 둘 돌을 다시 고른다.
- [처음으로 돌아가기] : 전적을 0승부터 다시 시작한다.
''')