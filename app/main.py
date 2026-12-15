"""실행: streamlit run app/main.py"""

import sys
from pathlib import Path

import streamlit as st

# `streamlit run app/main.py`로 실행해도 `import app`이 되도록 저장소 루트를 경로에 추가
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import db  # noqa: E402
from app.ui import demo, pages  # noqa: E402

STYLESHEET = Path(__file__).resolve().parent / "ui" / "ledger.css"

PAGES = {
    "대시보드": pages.dashboard,
    "내역 입력": pages.add_entry,
    "내역 조회": pages.history,
    "파일 가져오기": pages.import_file,
    "통계": pages.statistics,
    "예산 설정": pages.budgets,
}


@st.cache_resource
def get_connection():
    return db.connect(check_same_thread=False)


def main() -> None:
    st.set_page_config(page_title="스마트 가계부", page_icon="💰", layout="wide")
    st.html(STYLESHEET)
    st.sidebar.title("💰 스마트 가계부")
    choice = st.sidebar.radio("메뉴", list(PAGES), key="ledger_page")

    demo_conn = st.session_state.get("demo_connection")
    if demo_conn is not None:
        st.sidebar.caption("체험 모드 · 변경 사항은 이 세션에만 적용됩니다.")
        st.sidebar.button("체험 종료", on_click=demo.stop, width="stretch")
        if choice == "예산 설정":
            pages.budgets(demo_conn, initial_month=demo.BUDGET_MONTH)
        else:
            PAGES[choice](demo_conn)
    else:
        st.sidebar.button("예시 데이터로 체험", on_click=demo.start, width="stretch")
        PAGES[choice](get_connection())


main()
