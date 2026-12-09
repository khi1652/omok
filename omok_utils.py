SIZE = 15        # 판 크기 (15×15)
WIN = 5          # 몇 개를 이으면 이기나
EMPTY = '·'      # 빈 칸
BLACK = '흑'     # 흑돌
WHITE = '백'     # 백돌


# [블록 1] 빈 판 만들기 : SIZE×SIZE 2차원 리스트
def make_board():
    board = []
    for r in range(SIZE):
        row = []
        for c in range(SIZE):
            row.append(EMPTY)
        board.append(row)
    return board


# [블록 2] (r, c)가 판 안에 있는가?
def in_board(r, c):
    return 0 <= r < SIZE and 0 <= c < SIZE


# [블록 3] 둘 수 있는 칸인가? : 판 안이고, 비어 있어야 한다
def can_place(board, r, c):
    if not in_board(r, c):
        return False
    return board[r][c] == EMPTY


# [블록 4] (r, c)에서 (dr, dc) 방향으로 같은 돌이 몇 개 이어지나 (시작 칸 제외)
def count_dir(board, r, c, dr, dc):
    stone = board[r][c]
    count = 0
    r = r + dr
    c = c + dc
    while in_board(r, c) and board[r][c] == stone:
        count += 1
        r = r + dr
        c = c + dc
    return count


# [블록 5] 방금 둔 (r, c)로 이겼는가? : 흑은 정확히 5, 백은 5 이상
# [AI 활용 - 코드 작성]
# 흑 · 백 승리 조건의 비교 연산자를 Claude에게 질문함.
# 흑은 == (정확히 5개), 백은 >= (5개 이상)를 쓰라는 답을 받아 빈칸을 채움.
def is_win(board, r, c):
    stone = board[r][c]                      # 방금 둔 돌 : '흑' 또는 '백'
    for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        total = 1 + count_dir(board, r, c, dr, dc) + count_dir(board, r, c, -dr, -dc)
        if stone == BLACK and total == WIN:  # 흑 : 정확히 5개
            return True
        if stone == WHITE and total >= WIN:  # 백 : 5개 이상
            return True
    return False


# [블록 6] (dr, dc) 줄이 열린 3인가? : 딱 3개가 이어지고 양 끝이 빈 칸
def is_open_three(board, r, c, dr, dc):
    a = count_dir(board, r, c, dr, dc)       # 한쪽 방향
    b = count_dir(board, r, c, -dr, -dc)     # 반대 방향
    if 1 + a + b != 3:
        return False
    r1 = r + (a + 1) * dr                    # 한쪽 끝 바로 다음 칸
    c1 = c + (a + 1) * dc
    r2 = r - (b + 1) * dr                    # 반대쪽 끝 바로 다음 칸
    c2 = c - (b + 1) * dc
    return can_place(board, r1, c1) and can_place(board, r2, c2)


# [블록 7] 3-3인가? : 열린 3이 두 줄 이상 생기면 금지
def is_double_three(board, r, c):
    count = 0
    for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        if is_open_three(board, r, c, dr, dc):
            count += 1
    return count >= 2


# [블록 8] 판이 꽉 찼는가? (무승부)
def is_full(board):
    for row in board:
        if EMPTY in row:
            return False
    return True


# [블록 9] 다음 차례 : 흑 / 백
def next_turn(stone):
    if stone == BLACK:
        return WHITE
    return BLACK


# [블록 10] 판을 화면용 글자로 (콘솔용)
def board_text(board):
    shape = {BLACK: '●', WHITE: '○', EMPTY: '·'}
    head = '   '
    for c in range(SIZE):
        head += str(c % 10) + ' '
    lines = [head]
    for r in range(SIZE):
        line = []
        for c in range(SIZE):
            line.append(shape[board[r][c]])
        lines.append(f'{r:2} ' + ' '.join(line))
    return '\n'.join(lines)


    
# [블록 11] 장목인가? : 한 줄이라도 6개 이상(total > WIN)이면 True
# [AI 활용 - 코드 작성]
# 함수 전체를 Claude가 작성함. is_win과 같은 구조로 4줄을 검사하고,
# 6개 이상인 줄이 하나라도 있으면 바로 True를 돌려줌.
def is_overline(board, r, c):
    for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        total = 1 + count_dir(board, r, c, dr, dc) + count_dir(board, r, c, -dr, -dc)
        if total > WIN:
            return True
    return False

# [블록 12] (r, c)가 지금 차례 stone에게 금지 자리인가? (심화 B)
def is_forbidden(board, r, c, stone):
    if stone == WHITE:                   # 백은 금지 규칙이 없음 (심화 A)
        return False
    if not can_place(board, r, c):       # 이미 돌이 있는 칸은 검사 안 함
        return False
    board[r][c] = stone                  # ① 놓아 보기
    result = False
    if not is_win(board, r, c):          # ② 이기는 자리는 금지 아님
        result = is_double_three(board, r, c) or is_overline(board, r, c)
     # [AI 활용 - 오류 수정]
    # 금지 자리 검사 후 판 전체에 흑돌이 생기는 문제를 Claude에게 질문함.
    # 놓아 본 돌을 되돌리지 않은 것이 원인 → 검사가 끝나면 반드시 빈 칸으로 되돌림.
    board[r][c] = EMPTY                  # ③ 되돌리기
    return result