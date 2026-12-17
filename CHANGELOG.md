# Changelog

이 프로젝트의 주요 변경 사항을 기록합니다. 형식은 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/)를 따르고, 버전은 [Semantic Versioning](https://semver.org/lang/ko/)을 따릅니다.

## [Unreleased]

## [1.0.0] - 2026-12-18

첫 정식 릴리스입니다.

### Added
- 거래 내역 DB(SQLite): 등록·조회·수정·삭제, 월별 예산 저장
- 은행 CSV/XLSX 가져오기: 한글 열 이름, 입금·출금 열, UTF-8·CP949, 여러 날짜 형식, DB와의 중복 제거
- 가맹점명 키워드 + 금액 부호 기반 자동 카테고리 분류, 사용자 규칙 추가(`add_rule`)
- 수입·지출 요약, 월별·카테고리별 통계, Plotly 원형·선 그래프
- 월·카테고리별 예산 계산(`check_budgets`)과 예산 설정 화면 (80% 경고, 100% 초과 알림)
- Streamlit 화면: 대시보드, 내역 입력, 내역 조회·수정·삭제, 파일 가져오기, 통계, 예산 설정
- 직접 입력한 지출의 자동 카테고리 분류
- 은행 입금·출금 형식 예시 파일 `data/sample_bank.csv`
- 체험 모드: **예시 데이터로 체험** 버튼으로 예시 거래와 예산을 세션 전용 메모리 DB에서 확인
- 밝은 테마 화면 디자인 (`.streamlit/config.toml`, `app/ui/ledger.css`)
- 테스트: DB, 가져오기, 분류, 통계, 예산

### Changed
- DB 파일(`ledger.db`)을 실행 위치와 상관없이 프로젝트 루트에 저장
- CI가 `dev` 브랜치에서도 실행
- Streamlit의 `use_container_width`를 `width="stretch"`로 교체
- 최소 Streamlit 버전을 1.49로 올림 (`width="stretch"` 버튼, 새 테마 옵션 사용)
- 예산 설정 화면: 카테고리를 바꾸면 저장된 예산 금액이 바로 표시되도록 개선

### Fixed
- 날짜를 읽지 못한 행이 경고 없이 사라지던 문제 (이제 행 번호와 함께 오류 표시)
- 유니코드 마이너스(`−`) 금액을 읽지 못해 가져오기가 실패하던 문제
- `이자카야`→수입, `KTX`→통신처럼 키워드 일부만 맞아 잘못 분류되던 문제
- 같은 파일 안의 동일한 거래가 1건으로 합쳐지던 문제
- `1,2,3`처럼 잘못된 금액이 숫자로 읽히던 문제 (이제 행 번호와 함께 오류 표시)
- 공백만 다른 분류 키워드가 중복 추가되던 문제

[Unreleased]: https://github.com/khan4ik04/smart-ledger/compare/v1.0.0...dev
[1.0.0]: https://github.com/khan4ik04/smart-ledger/releases/tag/v1.0.0
