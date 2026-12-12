# 코드명 : B01 스도쿠: 4x4 백트래킹(알고리즘 13분반)
# 작성일 : 2026-11-13 ~ 2026-11~20
# 작성자 : 컴퓨터공학부 박교범 / 김주영

from sudoku import candidates as candidates, solve_sudoku as solve_sudoku

# 0은 아직 채우지 않은 빈칸입니다.
original = [
    [1, 2, 0, 0],
    [4, 3, 0, 0],
    [2, 0, 0, 4],
    [0, 0, 0, 1],
]


def show_case(title, puzzle, method):
    solved, puts, undos = solve_sudoku(puzzle, method)
    print(f"\n[{title}]")
    print("입력:")
    for row in puzzle:
        print(row)
    print("결과:")
    if solved:
        for row in solved:
            print(row)
    else:
        print("해결할 수 없습니다.")
    print(f"숫자 배치 횟수: {puts}회 / 되돌리기 횟수: {undos}회")
    return solved, puts, undos


if __name__ == "__main__":
    solved1, _, _ = show_case("원본 - 왼쪽 위부터", original, "first")
    solved2, _, _ = show_case("원본 - 후보 적은 칸부터", original, "fewest")

    changed = [row[:] for row in original]
    changed[0][2] = 4  # 원본에서 한 칸을 미리 채운 변경 사례
    solved3, _, _ = show_case("변경 입력 - 왼쪽 위부터", changed, "first")

    assert solved1 == solved2 == solved3, "서로 다른 답이 나왔습니다."
