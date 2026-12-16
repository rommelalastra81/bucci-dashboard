import hashlib
import secrets
import sqlite3

import pandas as pd
import streamlit as st

from database import get_connection


def _hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("ascii"), 100_000
    )
    return f"{salt}${digest.hex()}"


def fetch_users() -> pd.DataFrame:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, firstname, lastname, username, isadmin
            FROM users
            ORDER BY id
            """
        ).fetchall()
    return pd.DataFrame(
        rows,
        columns=["id", "firstname", "lastname", "username", "isadmin"],
    )


def username_taken(username: str, exclude_id: int | None = None) -> bool:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id
            FROM users
            WHERE username = ? AND (? IS NULL OR id != ?)
            """,
            (username, exclude_id, exclude_id),
        ).fetchone()
    return row is not None


def create_user(firstname: str, lastname: str, username: str, password: str, isadmin: bool) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO users (firstname, lastname, username, password, isadmin)
            VALUES (?, ?, ?, ?, ?)
            """,
            (firstname, lastname, username, _hash_password(password), isadmin),
        )


def update_user(
    user_id: int,
    firstname: str,
    lastname: str,
    username: str,
    password: str,
    isadmin: bool,  
) -> None:
    with get_connection() as connection:
        if password:
            connection.execute(
                """
                UPDATE users
                SET firstname = ?, lastname = ?, username = ?, password = ?, isadmin = ?
                WHERE id = ?
                """,
                (firstname, lastname, username, _hash_password(password), isadmin, user_id),
            )
        else:
            connection.execute(
                """
                UPDATE users
                SET firstname = ?, lastname = ?, username = ?, isadmin = ?
                WHERE id = ?
                """,
                (firstname, lastname, username, isadmin, user_id),
            )


def delete_user(user_id: int) -> None:
    with get_connection() as connection:
        connection.execute("DELETE FROM users WHERE id = ?", (user_id,))


def _clean(value: str) -> str:
    return value.strip()


def _require_fields(*values: str) -> bool:
    if any(not value for value in values):
        st.error("First name, last name, and username are required.")
        return False
    return True


st.title("Account Management")
st.caption("Create, update, and delete dashboard users.")

users = fetch_users()
st.subheader("Users")
if users.empty:
    st.info("No users yet.")
else:
    st.dataframe(
        users,
        hide_index=True,
        width="stretch",
        column_config={
            "id": st.column_config.NumberColumn("ID", format="%d"),
            "firstname": "First name",
            "lastname": "Last name",
            "username": "Username",
            "isadmin": "Is Admin"
        },
    )

create_tab, edit_tab = st.tabs(["Create user", "Update or delete"])

with create_tab:
    with st.form("create_user", clear_on_submit=True):
        firstname = st.text_input("First name")
        lastname = st.text_input("Last name")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        isadmin = st.checkbox("Is admin")
        submitted = st.form_submit_button("Create user")

    if submitted:
        firstname = _clean(firstname)
        lastname = _clean(lastname)
        username = _clean(username)
        isadmin = bool(isadmin)
        if _require_fields(firstname, lastname, username) and password:
            if username_taken(username):
                st.error(f"Username '{username}' is already taken.")
            else:
                try:
                    create_user(firstname, lastname, username, password, isadmin)
                except sqlite3.Error as error:
                    st.error(f"Could not create user: {error}")
                else:
                    st.success(f"Created user '{username}'.")
                    st.rerun()
        elif not password:
            st.error("Password is required.")

with edit_tab:
    if users.empty:
        st.info("Create a user before editing or deleting.")
    else:
        labels = {
            int(row.id): f"{row.username} — {row.firstname} {row.lastname}"
            for row in users.itertuples(index=False)
        }
        selected_id = st.selectbox(
            "User",
            options=list(labels),
            format_func=labels.get,
        )
        selected = users.loc[users["id"] == selected_id].iloc[0]

        with st.form("update_user"):
            firstname = st.text_input("First name", value=selected["firstname"])
            lastname = st.text_input("Last name", value=selected["lastname"])
            username = st.text_input("Username", value=selected["username"])
            password = st.text_input(
                "New password",
                type="password",
                help="Leave blank to keep the current password.",
            )
            submitted = st.form_submit_button("Save changes")

        if submitted:
            firstname = _clean(firstname)
            lastname = _clean(lastname)
            username = _clean(username)
            if _require_fields(firstname, lastname, username):
                if username_taken(username, exclude_id=int(selected_id)):
                    st.error(f"Username '{username}' is already taken.")
                else:
                    try:
                        update_user(
                            int(selected_id),
                            firstname,
                            lastname,
                            username,
                            password,
                        )
                    except sqlite3.Error as error:
                        st.error(f"Could not update user: {error}")
                    else:
                        st.success(f"Updated user '{username}'.")
                        st.rerun()

        st.divider()
        confirm_delete = st.checkbox(
            f"Delete {selected['username']}",
            key=f"confirm_delete_{selected_id}",
        )
        if st.button("Delete user", disabled=not confirm_delete):
            try:
                delete_user(int(selected_id))
            except sqlite3.Error as error:
                st.error(f"Could not delete user: {error}")
            else:
                st.success(f"Deleted user '{selected['username']}'.")
                st.rerun()
