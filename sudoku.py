"""4×4 및 9×9 스도쿠의 후보 계산과 백트래킹."""

from math import isqrt


def box_cells(row, col, box):
    start_row = row // box * box
    start_col = col // box * box
    return [
        (r, c)
        for r in range(start_row, start_row + box)
        for c in range(start_col, start_col + box)
    ]


def validate_puzzle(puzzle):
    """정사각형 보드의 값 범위와 초기 단서의 중복 여부를 확인합니다."""
    if not isinstance(puzzle, (list, tuple)) or len(puzzle) not in (4, 9):
        raise ValueError("스도쿠 보드는 4×4 또는 9×9여야 합니다.")

    size = len(puzzle)
    box = isqrt(size)
    if any(not isinstance(row, (list, tuple)) or len(row) != size for row in puzzle):
        raise ValueError(f"모든 행에 숫자가 {size}개씩 있어야 합니다.")
    if any(type(value) is not int or not 0 <= value <= size for row in puzzle for value in row):
        raise ValueError(f"칸에는 0부터 {size}까지의 정수만 넣을 수 있습니다.")

    units = [
        puzzle,
        list(zip(*puzzle)),
        [
            [puzzle[r][c] for r, c in box_cells(row, col, box)]
            for row in range(0, size, box)
            for col in range(0, size, box)
        ],
    ]
    for label, group in zip(("행", "열", "구역"), units):
        for index, values in enumerate(group, start=1):
            clues = [value for value in values if value]
            if len(clues) != len(set(clues)):
                raise ValueError(f"{index}번째 {label}에 같은 단서가 두 번 나옵니다.")


def candidates(board, r, c):
    """r행 c열에 놓을 수 있는 숫자를 오름차순으로 반환합니다."""
    size = len(board)
    used = set(board[r])
    used.update(board[row][c] for row in range(size))
    used.update(board[row][col] for row, col in box_cells(r, c, isqrt(size)))
    return [value for value in range(1, size + 1) if value not in used]


def solve_sudoku(puzzle, method="first"):
    """(첫 번째 해 또는 None, 배치 횟수, 되돌리기 횟수)를 반환합니다."""
    if method not in ("first", "fewest"):
        raise ValueError("탐색 방식은 first 또는 fewest여야 합니다.")
    validate_puzzle(puzzle)

    size = len(puzzle)
    board = [list(row) for row in puzzle]
    blanks = [(r, c) for r in range(size) for c in range(size) if not board[r][c]]
    put_count = 0
    undo_count = 0

    def backtrack():
        nonlocal put_count, undo_count
        remaining = ((r, c) for r, c in blanks if not board[r][c])
        options = ((r, c, candidates(board, r, c)) for r, c in remaining)

        # first는 맨 앞의 빈칸, fewest는 후보가 가장 적은 빈칸을 고릅니다.
        if method == "fewest":
            cell = min(options, key=lambda item: len(item[2]), default=None)
        else:
            cell = next(options, None)
        if cell is None:
            return True

        r, c, values = cell
        for number in values:
            board[r][c] = number
            put_count += 1
            if backtrack():
                return True
            board[r][c] = 0
            undo_count += 1
        return False

    success = backtrack()
    return board if success else None, put_count, undo_count
