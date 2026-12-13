import streamlit as st

pages = {
    "Main Page": [
        st.Page("home.py", title="Home"),
        st.Page("line_graphs.py", title="Line Graph"),
    ],
    "Settings": [
        st.Page("account_management.py", title="Account Management"),
    ],
}

pg = st.navigation(pages)
pg.run()