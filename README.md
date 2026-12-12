# B01 스도쿠 해결 알고리즘

**빈칸이 있는 4×4·9×9 스도쿠를 Python 백트래킹으로 풀고, 빈칸을 고르는 순서에 따라 숫자를 넣고 되돌리는 횟수가 어떻게 달라지는지 비교합니다.** 선문대학교 알고리즘 13분반 팀 프로젝트입니다.

[알고리즘 설계](docs/design.md) · [발표 슬라이드 PDF](docs/presentation.pdf) · [발표 영상](https://www.youtube.com/watch?v=KIm1mxMaGYI)

```text
4×4 입력 (0은 빈칸)      완성 보드
1 2 | 0 0               1 2 | 4 3
4 3 | 0 0               4 3 | 1 2
----+----               ----+----
2 0 | 0 4               2 1 | 3 4
0 0 | 0 1               3 4 | 2 1
```

## 빠른 실행

Python 3.11 이상에서 저장소를 내려받습니다.

```bash
git clone https://github.com/Ryoqon-dev/Algorithm_2-2.git
cd Algorithm_2-2
python B01_스도쿠_시연코드.py
```

4×4 시연은 Python 표준 라이브러리로 실행됩니다.

| 4×4 시연 조건 | 숫자 배치 | 되돌리기 |
| --- | ---: | ---: |
| 원본에서 왼쪽 위 빈칸부터 | 10회 | 1회 |
| 원본에서 후보가 가장 적은 빈칸부터 | 9회 | 0회 |
| 1행 3열에 4를 미리 넣은 뒤 왼쪽 위부터 | 8회 | 0회 |

첫 두 행은 같은 입력에서 탐색 순서만 바꾼 결과입니다. 세 번째는 단서가 하나 추가된 입력입니다.

### 9×9 문제 풀이와 검증

```bash
python -m pip install -r requirements.txt
python verify_sudoku.py          # 저장소에 포함된 9×9 예제
python verify_sudoku.py --api    # Dosuku 공개 API의 9×9 문제
python -m pytest -q
```

두 백트래킹 전략으로 푼 뒤 `python-constraint2`로도 풀어 봅니다. 각 해가 초기 단서와 행·열·구역 규칙을 만족하는지 확인합니다. `--api`는 인터넷으로 퍼즐과 제공 해를 한 건 받아 비교하며 API 키 없이 실행됩니다. 여러 유효 해를 찾으면 출력에 표시합니다.

## 풀이 방식

1. 같은 행·열·구역에 이미 쓰인 숫자를 빼서 빈칸의 후보를 구합니다.
2. `first`는 왼쪽 위에서 처음 만나는 빈칸을, `fewest`는 후보가 가장 적은 빈칸을 선택합니다.
3. 후보를 하나 넣고 재귀 호출합니다. 막히면 해당 칸을 0으로 되돌리고 다음 후보를 시도합니다.

## 설계와 발표 자료

| 자료 | 내용 |
| --- | --- |
| [핵심 알고리즘](sudoku.py) | 입력 검증과 4×4·9×9 백트래킹 |
| [9×9 교차 검증 코드](verify_sudoku.py) · [자동 테스트](tests/test_sudoku.py) | 공개 API 연동, 독립 풀이, 회귀 검증 |
| [알고리즘 설계](docs/design.md) | 탐색 순서, 계산량, 4×4·9×9 실험 결과 |
| [사전 계획서](docs/project-plan.docx) · [최종 설계 토의](docs/design-notes.docx) | 팀의 설계 과정과 발표 준비 |
| [발표 PDF](docs/presentation.pdf) · [PowerPoint](docs/presentation.pptx) · [대본](docs/presentation-script.docx) | 백트래킹의 원리, 코드 시연, 비교 결과 |

## 오픈소스·공개 API 활용

| 제출 항목 | 이름 | 프로젝트에서 한 일 |
| --- | --- | --- |
| 오픈소스 도구 | [pytest](https://docs.pytest.org/en/stable/) | 4×4 시연 결과와 횟수, 9×9 교차 검증, 잘못된 입력 및 API 응답을 자동 테스트했습니다. |
| 오픈소스 라이브러리 | [python-constraint2](https://pypi.org/project/python-constraint2/) | `AllDifferentConstraint`로 행·열·구역을 모델링해 직접 구현한 풀이와 별도로 해를 구했습니다. |
| 공공데이터/OpenAPI | [Dosuku 공개 Sudoku API](https://sudoku-api.vercel.app/) | Raghav Gupta가 제공하는 공개 API에서 9×9 퍼즐·난이도·제공 해를 받아 실제 풀이 검증에 사용했습니다. |

팀 B01 · 박교범, 김주영
