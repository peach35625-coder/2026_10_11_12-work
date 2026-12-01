# pyright: reportUnusedCallResult=false

import streamlit as st

st.set_page_config(
    page_title="創意提案 | Mori Studio",
    page_icon=":material/auto_awesome:",
    layout="wide",
)

st.badge("MORI STUDIO  ·  創意工作室", icon=":material/auto_awesome:")

intro, process = st.columns([1.35, 0.9], gap="large", vertical_alignment="center")

with intro:
    st.title("讓好點子，成為看得見的成果。")
    st.write("每個好作品，都從一次真誠的對話開始。告訴我們你的想法，一起找到最適合的創作方向。")
    st.caption("品牌識別　·　網站設計　·　數位體驗")

with process:
    with st.container(border=True):
        st.caption("從想法到作品")
        st.subheader("簡單三步，開啟合作")
        st.markdown(":material/chat_bubble_outline: **聊聊想法**　分享你的目標與靈感")
        st.markdown(":material/lightbulb: **整理方向**　一起釐清需求與可能性")
        st.markdown(":material/auto_awesome: **開始創作**　把好點子化為實際成果")

st.space("medium")

form_column, note_column = st.columns([1.35, 0.9], gap="large", vertical_alignment="top")

with form_column:
    with st.container(border=True):
        st.badge("展示模式", icon=":material/visibility:")
        st.subheader("說說你的專案")
        st.caption("填寫表單體驗頁面互動；內容不會被儲存。")

        with st.form("project_inquiry"):
            name_column, email_column = st.columns(2)
            with name_column:
                name = st.text_input("怎麼稱呼你？", placeholder="你的名字")
            with email_column:
                email = st.text_input("電子郵件", placeholder="name@example.com")

            project_type = st.selectbox(
                "這次想合作什麼？",
                ["品牌識別", "網站設計", "數位體驗", "還在探索中"],
            )

            brief = st.text_area(
                "簡單分享你的想法",
                placeholder="例如：想為新品牌打造一個清晰、有記憶點的形象……",
                height=120,
            )

            submitted = st.form_submit_button(
                "送出提案",
                type="primary",
                icon=":material/arrow_forward:",
                width="stretch",
            )

        if submitted:
            if not name.strip() or not email.strip() or not brief.strip():
                st.warning(
                    "請填寫稱呼、電子郵件和專案想法，再試一次。",
                    icon=":material/info:",
                )
            else:
                st.success(
                    f"謝謝你，{name.strip()}！「{project_type}」提案體驗已完成，表單內容不會被儲存。",
                    icon=":material/check_circle:",
                )

with note_column:
    with st.container(border=True):
        st.caption("A LITTLE NOTE")
        st.subheader("好的合作，從理解開始。")
        st.write("不需要一開始就有完整答案。一個念頭、一個問題，或一個想改變的地方，都可以是很好的起點。")
        st.space("small")
        st.badge("品牌 × 設計 × 故事", icon=":material/auto_awesome:")
        st.caption("這是一個介面展示，不會連接資料庫或保存任何資料。")

st.space("large")
st.caption("MORI STUDIO　·　把想法，慢慢做成喜歡的樣子。")
