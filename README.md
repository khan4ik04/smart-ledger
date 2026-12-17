# 💰 Smart Ledger — 스마트 가계부 관리 시스템

은행 거래 내역을 불러와 지출을 **자동으로 분류**하고, **예산 초과를 알려 주며**, 월별 소비 패턴을 **그래프**로 보여 주는 Python 기반 오픈소스 가계부입니다.
모든 데이터는 사용자 PC의 SQLite 파일에만 저장되며 외부로 전송되지 않습니다.

[![CI](https://github.com/khan4ik04/smart-ledger/actions/workflows/ci.yml/badge.svg?branch=dev)](https://github.com/khan4ik04/smart-ledger/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

## 주요 기능 (v1.0.0)

| 기능 | 설명 |
|---|---|
| 수입·지출 관리 | 거래 등록·수정·삭제, 기간·카테고리·구분별 조회 |
| 파일 가져오기 | 은행 CSV(UTF-8·CP949)·XLSX, 한글 열 이름(`거래일자`, `적요`, `입금액`/`출금액` 등) 자동 인식, DB와 중복되는 거래 제외 |
| 자동 카테고리 분류 | 가맹점명 키워드 + 금액 부호로 분류 (`data/category_rules.json`), 직접 입력한 지출에도 적용 |
| 통계와 그래프 | 총수입·총지출·잔액, 카테고리별 지출 비율(원형), 월별 지출 추이(선) |
| 예산 관리 | 월·카테고리별 예산, 사용률 진행 막대, 80% 이상 경고·100% 이상 초과 알림 |
| 체험 모드 | **예시 데이터로 체험** 버튼으로 예시 거래·예산을 바로 확인 (세션에서만 유지, `ledger.db`에 저장 안 됨) |

## 설치 및 실행

```bash
git clone https://github.com/khan4ik04/smart-ledger.git
cd smart-ledger
python -m venv .venv
# Windows: .venv\Scripts\activate   /   macOS·Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
streamlit run app/main.py
```

이미 가상환경이 있다면 `pip install -U -r requirements-dev.txt`로 Streamlit을 1.49 이상으로 올려 주세요. (더 낮은 버전에서는 실행 시 오류가 납니다.)

브라우저에서 http://localhost:8501 이 열립니다. 거래 데이터는 프로젝트 폴더의 `ledger.db`에 저장됩니다.

## 사용 방법

거래가 없는 상태에서 **예시 데이터로 체험**을 누르면 그래프와 예산 경고를 바로 볼 수 있습니다. 체험 데이터는 브라우저 세션에서만 유지됩니다.

1. **파일 가져오기** — 예시 파일 `data/sample_bank.csv`(은행 입금·출금 형식) 또는 `data/sample_transactions.csv`를 올리면 미리보기가 나오고, `N건 저장`을 누르면 저장됩니다. 이미 저장된 거래는 자동으로 빠집니다.
2. **내역 입력** — 날짜·구분·금액·내용을 입력합니다. 지출의 카테고리를 `미분류`로 두면 가맹점명으로 자동 분류됩니다.
3. **내역 조회** — 기간·카테고리·구분으로 거래를 찾고, 아래에서 선택한 거래를 수정하거나 삭제합니다.
4. **통계 / 대시보드** — 수입·지출 합계와 그래프를 확인합니다.
5. **예산 설정** — 월과 카테고리를 골라 예산을 저장하면 사용률과 경고가 표시됩니다.

분류 키워드를 추가하려면 `data/category_rules.json`에 `"카테고리": ["키워드", ...]` 형식으로 적으면 됩니다.

## 테스트

```bash
pytest --cov=app
ruff check .
```

CI(GitHub Actions)는 PR마다 Ruff 검사와 테스트를 실행합니다.

## 프로젝트 구조

```
app/
  main.py          Streamlit 진입점
  db/              SQLite 저장소 (거래 CRUD, 예산)
  importer/        파일 가져오기, 자동 카테고리 분류
  analytics/       통계, 차트, 예산 경고
  ui/              화면 (pages.py, budget_page.py)
data/              예시 데이터(sample_*.csv), 분류 규칙(category_rules.json)
docs/              설계 문서
tests/             pytest 테스트 (DB, 가져오기, 분류, 통계, 예산)
```

모듈 간 함수 규약은 [docs/architecture.md](docs/architecture.md)를 참고하세요.

## 기여하기

[CONTRIBUTING.md](CONTRIBUTING.md)를 먼저 읽어 주세요. 분류 키워드 추가는 `data/category_rules.json`만 고치면 되는 좋은 첫 기여입니다.

## 사용한 오픈소스

| 프로젝트 | 용도 | 라이선스 |
|---|---|---|
| [Streamlit](https://github.com/streamlit/streamlit) | 웹 UI | Apache 2.0 |
| [pandas](https://github.com/pandas-dev/pandas) | 데이터 처리 | BSD-3-Clause |
| [Plotly](https://github.com/plotly/plotly.py) | 차트 | MIT |
| [openpyxl](https://foss.heptapod.net/openpyxl/openpyxl) | Excel 읽기 | MIT |
| [pytest](https://github.com/pytest-dev/pytest) | 테스트 | MIT |
| [SQLite](https://www.sqlite.org) | 데이터베이스 | Public Domain |

## 라이선스

[MIT](LICENSE) © 2026 Smart Ledger Team
