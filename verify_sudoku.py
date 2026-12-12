"""공개 9×9 퍼즐 또는 내장 예제를 풀고 두 종류의 풀이를 비교합니다."""

import argparse
import json
from math import isqrt
from urllib.request import urlopen

from constraint import AllDifferentConstraint, Problem

from sudoku import solve_sudoku, validate_puzzle


DOSUKU_URL = "https://sudoku-api.vercel.app/api/dosuku"
OFFLINE_PUZZLE = [
    [0, 0, 3, 4, 0, 0, 0, 0, 9],
    [0, 0, 6, 7, 0, 9, 0, 2, 3],
    [0, 8, 0, 0, 2, 0, 4, 5, 0],
    [0, 0, 4, 5, 6, 0, 8, 0, 1],
    [5, 0, 7, 8, 0, 1, 0, 3, 4],
    [0, 9, 0, 2, 0, 0, 0, 0, 0],
    [3, 4, 0, 0, 0, 0, 0, 1, 0],
    [6, 0, 8, 0, 1, 2, 0, 4, 0],
    [0, 1, 0, 0, 4, 0, 6, 0, 8],
]


def solve_with_constraints(puzzle):
    """각 칸을 변수로 두고 행·열·구역마다 서로 다른 값을 제약합니다."""
    validate_puzzle(puzzle)
    size = len(puzzle)
    box = isqrt(size)
    digits = range(1, size + 1)
    problem = Problem()

    for row, values in enumerate(puzzle):
        for col, clue in enumerate(values):
            problem.addVariable((row, col), [clue] if clue else digits)

    for index in range(size):
        problem.addConstraint(AllDifferentConstraint(), [(index, col) for col in range(size)])
        problem.addConstraint(AllDifferentConstraint(), [(row, index) for row in range(size)])
    for top in range(0, size, box):
        for left in range(0, size, box):
            problem.addConstraint(AllDifferentConstraint(), [
                (top + row, left + col) for row in range(box) for col in range(box)
            ])

    solution = problem.getSolution()
    if solution is None:
        return None
    return [[solution[row, col] for col in range(size)] for row in range(size)]


def validate_solution(puzzle, solution):
    validate_puzzle(solution)
    if len(solution) != len(puzzle):
        raise ValueError("완성 보드와 입력 보드의 크기가 다릅니다.")
    for clues, values in zip(puzzle, solution):
        if 0 in values or any(clue and clue != value for clue, value in zip(clues, values)):
            raise ValueError("완성 보드에 빈칸이 있거나 초기 단서와 일치하지 않습니다.")


def fetch_dosuku():
    """API의 9×9 문제, 제공 정답, 난이도를 읽고 형식과 단서를 확인합니다."""
    try:
        with urlopen(DOSUKU_URL, timeout=10) as response:
            payload = json.load(response)
        grid = payload["newboard"]["grids"][0]
        puzzle, reference, difficulty = grid["value"], grid["solution"], grid["difficulty"]
    except (IndexError, KeyError, TypeError, ValueError) as error:
        raise ValueError("Dosuku 응답에서 퍼즐과 정답을 읽을 수 없습니다.") from error

    validate_puzzle(puzzle)
    if len(puzzle) != 9 or not isinstance(difficulty, str):
        raise ValueError("Dosuku 응답의 보드 크기 또는 난이도가 예상 형식과 다릅니다.")
    validate_solution(puzzle, reference)
    return puzzle, reference, difficulty


def verify(puzzle):
    first = solve_sudoku(puzzle, "first")
    fewest = solve_sudoku(puzzle, "fewest")
    independent = solve_with_constraints(puzzle)
    for label, solution in (("first", first[0]), ("fewest", fewest[0]), ("python-constraint2", independent)):
        if solution is None:
            raise ValueError(f"{label} 풀이에서 해를 찾지 못했습니다.")
        validate_solution(puzzle, solution)
    return first, fewest, independent


def print_board(board):
    for row in board:
        print(" ".join(str(value) if value else "." for value in row))


def main():
    parser = argparse.ArgumentParser(description="9×9 스도쿠 풀이를 교차 검증합니다.")
    parser.add_argument("--api", action="store_true", help="Dosuku API에서 퍼즐 한 개를 가져옵니다.")
    args = parser.parse_args()
    try:
        if args.api:
            puzzle, reference, difficulty = fetch_dosuku()
            source = f"Dosuku 공개 API ({difficulty})"
        else:
            puzzle, reference = OFFLINE_PUZZLE, None
            source = "내장 예제 (오프라인)"
        first, fewest, independent = verify(puzzle)
    except (OSError, ValueError) as error:
        parser.exit(1, f"검증 실패: {error}\n")

    print(f"문제 출처: {source}")
    print_board(puzzle)
    print("\n완성 보드 (최소 후보 우선)")
    print_board(fewest[0])
    print(f"왼쪽 위부터 (first): 배치 {first[1]}회 / 되돌리기 {first[2]}회")
    print(f"최소 후보 우선 (fewest): 배치 {fewest[1]}회 / 되돌리기 {fewest[2]}회")
    print("검증 성공: 두 백트래킹 전략과 python-constraint2의 결과가 모두 유효합니다.")
    if reference is not None:
        for label, board in (("first", first[0]), ("fewest", fewest[0]), ("python-constraint2", independent)):
            print(f"{label} / Dosuku 제공 해: {'일치' if board == reference else '다른 유효 해'}")
    boards = [first[0], fewest[0], independent]
    if reference is not None:
        boards.append(reference)
    if any(board != boards[0] for board in boards):
        print("이 퍼즐에는 서로 다른 유효 해가 둘 이상 있습니다.")


if __name__ == "__main__":
    main()
