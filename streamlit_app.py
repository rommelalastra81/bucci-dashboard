import streamlit as st

from account_setup import create_initial_admin
from auth import (
    authenticate_user,
    create_access_token,
    get_authenticated_user,
    has_users,
)


access_token = st.session_state.get("access_token")
authenticated_user = (
    get_authenticated_user(access_token) if isinstance(access_token, str) else None
)

if authenticated_user is None:
    st.session_state.pop("access_token", None)
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"] {
            display: none;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    #st.title("Login")

    if not has_users():
        st.info("No accounts exist yet. Create the initial admin account to continue.")
        with st.form("create_initial_admin"):
            firstname = st.text_input("First name")
            lastname = st.text_input("Last name")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create admin account")

        if submitted:
            if not all((firstname.strip(), lastname.strip(), username.strip(), password)):
                st.error("All fields are required.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            elif create_initial_admin(
                firstname.strip(), lastname.strip(), username.strip(), password
            ):
                try:
                    st.session_state["access_token"] = create_access_token(
                        username.strip()
                    )
                except RuntimeError as error:
                    st.error(str(error))
                else:
                    st.rerun()
            else:
                st.error("An account was created already. Please log in.")
    else:
        with st.form("login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")

        if submitted:
            username = username.strip()
            if authenticate_user(username, password):
                try:
                    st.session_state["access_token"] = create_access_token(username)
                except RuntimeError as error:
                    st.error(str(error))
                else:
                    st.rerun()
            else:
                st.error("Invalid username or password.")
    st.stop()

pages = {
    "Main Page": [
        st.Page("home.py", title="Home"),
        st.Page("graphs.py", title="Graph"),
        st.Page("bucci_graphs.py", title="Bucci Graph"),
    ],
    "Settings": [
        st.Page("account_management.py", title="Account Management"),
    ],
}

with st.sidebar:
    st.caption(f"Signed in as {authenticated_user}")
    if st.button("Log out"):
        st.session_state.pop("access_token", None)
        st.rerun()

pg = st.navigation(pages)
pg.run()