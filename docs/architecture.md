# 설계: 모듈 구조와 함수 규약

```
 ┌──────────── ui (Streamlit) ────────────┐
 │  대시보드 · 입력 · 조회 · 가져오기 · 통계 · 예산 │
 └──────┬───────────────┬─────────────────┘
        │               │
   importer         analytics
 (loader,          (stats, budget)
  categorizer)          │
        └──────┬────────┘
               ▼
              db  ──►  ledger.db (SQLite, 사용자 PC에만 저장)
```

## 공통 데이터 형식

거래 DataFrame (모든 모듈이 이 형식을 주고받음)

| 열 | 타입 | 설명 |
|---|---|---|
| id | int | DB에서 부여 (가져오기 단계에는 없음) |
| date | str | `YYYY-MM-DD` |
| description | str | 가맹점명·내용 |
| amount | int | 원 단위. **지출은 음수, 수입은 양수** |
| category | str | 분류 실패 시 `미분류` |
| memo | str | 비어 있을 수 있음 |

## 함수 규약

### `app.db` — 팀장 ✅ 구현됨
- `connect(db_path=DEFAULT_DB_PATH) -> Connection` (기본: 프로젝트 루트의 `ledger.db`, `":memory:"`는 테스트용)
- `add_transaction(conn, date, description, amount, category="미분류", memo="") -> int`
- `add_transactions(conn, df) -> int`
- `get_transactions(conn, start=None, end=None, category=None) -> DataFrame`
- `update_transaction(conn, tx_id, **fields) -> bool`
- `delete_transaction(conn, tx_id) -> bool`
- `set_budget(conn, category, month, amount)` / `get_budgets(conn, month) -> dict[str, int]`

### `app.importer` — 데이터 처리 ✅ 구현됨
- `loader.load_file(source, filename=None) -> DataFrame` (date, description, amount, memo)
- `loader.remove_duplicates(new, existing) -> DataFrame` (date·description·amount가 같은 거래를 DB에 있는 건수만큼 제외. 같은 파일 안의 동일 거래는 유지)
- `categorizer.load_rules(path) -> dict[str, list[str]]` (파일이 없으면 `{}`)
- `categorizer.save_rules(rules, path) -> None`
- `categorizer.add_rule(category, keyword, path) -> dict[str, list[str]]`
- `categorizer.categorize(description, rules, amount=None) -> str` (amount가 있으면 `수입`은 양수, 나머지는 음수에만 적용)
- `categorizer.categorize_frame(df, rules) -> DataFrame`

### `app.analytics` — 분석·시각화 ✅ 구현됨
- `stats.summary(df) -> {"income", "expense", "balance"}`
- `stats.by_category(df) -> DataFrame(category, total, ratio)`
- `stats.by_month(df) -> DataFrame(month, income, expense)`
- `stats.category_pie(df)`, `stats.monthly_line(df) -> plotly Figure`
- `budget.check_budgets(df, budgets) -> list[BudgetStatus]` (`BudgetStatus(category, budget, spent, ratio, level)`, level은 `ok` / `warning`(80% 이상) / `over`(100% 이상). 예산 0원에 지출이 있으면 ratio는 `inf`)

### `app.ui` — UI ✅ 구현됨
- `pages.*(conn)` 화면 함수: `dashboard`, `add_entry`, `history`, `import_file`, `statistics`, `budgets`
- `budget_page.render_budget_page(conn, initial_month=None)` 예산 설정 화면
- `demo.start()` / `demo.stop()` 체험 모드: 예시 CSV 2개와 예산(2026-11)을 메모리 DB(`:memory:`)에 넣어 세션에서만 사용
- 화면 디자인: `.streamlit/config.toml`(밝은 테마, 색상)과 `app/ui/ledger.css`(`main.py`에서 `st.html`로 적용)
- 모듈 오류는 화면에 메시지로 표시: `NotImplementedError` → "준비 중", `ValueError` → 오류 메시지
