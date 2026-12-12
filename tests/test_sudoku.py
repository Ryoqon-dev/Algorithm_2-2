import io
import json

import pytest

import verify_sudoku
from B01_스도쿠_시연코드 import original
from sudoku import solve_sudoku
from verify_sudoku import OFFLINE_PUZZLE, fetch_dosuku, solve_with_constraints, verify


DEMO_SOLUTION = [[1, 2, 4, 3], [4, 3, 1, 2], [2, 1, 3, 4], [3, 4, 2, 1]]
OFFLINE_SOLUTION = [
    [(row * 3 + row // 3 + col) % 9 + 1 for col in range(9)]
    for row in range(9)
]


@pytest.mark.parametrize(
    ("method", "prefilled", "counts"),
    [("first", False, (10, 1)), ("fewest", False, (9, 0)), ("first", True, (8, 0))],
)
def test_preserves_presentation_results(method, prefilled, counts):
    puzzle = [row[:] for row in original]
    if prefilled:
        puzzle[0][2] = 4
    before = [row[:] for row in puzzle]
    assert solve_sudoku(puzzle, method) == (DEMO_SOLUTION, *counts)
    assert puzzle == before


def test_nine_by_nine_puzzle_matches_constraint_solver():
    first, fewest, independent = verify(OFFLINE_PUZZLE)
    assert first == (OFFLINE_SOLUTION, 61, 17)
    assert fewest == (OFFLINE_SOLUTION, 44, 0)
    assert independent == OFFLINE_SOLUTION


def test_non_duplicate_unsatisfiable_board():
    puzzle = [[1, 2, 3, 0], [0, 0, 0, 4], [0, 0, 0, 0], [0, 0, 0, 0]]
    assert solve_sudoku(puzzle, "fewest") == (None, 0, 0)
    assert solve_with_constraints(puzzle) is None


@pytest.mark.parametrize("solver", [solve_sudoku, solve_with_constraints])
def test_rejects_conflicting_completed_grid(solver):
    puzzle = [row[:] for row in DEMO_SOLUTION]
    puzzle[0][0] = 2
    with pytest.raises(ValueError, match="같은 단서"):
        solver(puzzle)


@pytest.mark.parametrize(
    "puzzle",
    [
        [[0] * 3 for _ in range(3)],
        [[0] * 4 for _ in range(3)] + [[0, 0, 0]],
        [[0] * 4 for _ in range(3)] + [[0, 0, 0, 5]],
        [[0] * 4 for _ in range(3)] + [[0, 0, 0, True]],
    ],
)
def test_rejects_bad_shape_or_value(puzzle):
    with pytest.raises(ValueError):
        solve_sudoku(puzzle)


def test_rejects_unknown_strategy():
    with pytest.raises(ValueError, match="first 또는 fewest"):
        solve_sudoku(original, "unknown")


def set_api_response(monkeypatch, puzzle, reference):
    grid = {"value": puzzle, "solution": reference, "difficulty": "Easy"}
    payload = {"newboard": {"grids": [grid]}}

    def fake_urlopen(url, *, timeout):
        assert url == verify_sudoku.DOSUKU_URL
        assert timeout == 10
        return io.BytesIO(json.dumps(payload).encode())

    monkeypatch.setattr(verify_sudoku, "urlopen", fake_urlopen)


def test_api_payload_drives_both_solvers(monkeypatch):
    set_api_response(monkeypatch, OFFLINE_PUZZLE, OFFLINE_SOLUTION)
    puzzle, reference, difficulty = fetch_dosuku()
    assert difficulty == "Easy"
    first, fewest, independent = verify(puzzle)
    assert first[0] == fewest[0] == independent == reference


def test_api_comparison_accepts_a_different_valid_solution(monkeypatch, capsys):
    puzzle = [[0] * 9 for _ in range(9)]
    other_solution = [[10 - value for value in row] for row in OFFLINE_SOLUTION]
    set_api_response(monkeypatch, puzzle, other_solution)
    monkeypatch.setattr("sys.argv", ["verify_sudoku.py", "--api"])
    verify_sudoku.main()
    output = capsys.readouterr().out
    assert "다른 유효 해" in output
    assert "유효 해가 둘 이상" in output


def test_api_rejects_solution_that_disagrees_with_clues(monkeypatch):
    swapped = [[{3: 4, 4: 3}.get(value, value) for value in row] for row in OFFLINE_SOLUTION]
    set_api_response(monkeypatch, OFFLINE_PUZZLE, swapped)
    with pytest.raises(ValueError, match="초기 단서"):
        fetch_dosuku()
