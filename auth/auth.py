import bcrypt
import streamlit as st
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from config import ROLE_PERMISSIONS
from database.models import User, get_session


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def authenticate(username: str, password: str) -> User | None:
    session = get_session()
    try:
        user = session.query(User).filter(
            User.username == username, User.is_active.is_(True)
        ).first()
        if user and verify_password(password, user.password_hash):
            user.last_login = datetime.now(timezone.utc)
            session.commit()
            session.refresh(user)
            session.expunge(user)
            return user
        return None
    finally:
        session.close()


def create_user(
    session: Session,
    username: str,
    email: str,
    password: str,
    role: str,
    full_name: str,
) -> User:
    user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        role=role,
        full_name=full_name,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def init_session_state():
    defaults = {
        "authenticated": False,
        "user": None,
        "theme": "light",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def login_user(user: User):
    st.session_state.authenticated = True
    st.session_state.user = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "full_name": user.full_name,
    }


def logout_user():
    st.session_state.authenticated = False
    st.session_state.user = None


def get_current_user() -> dict | None:
    return st.session_state.get("user")


def get_current_role() -> str | None:
    user = get_current_user()
    return user["role"] if user else None


def has_permission(module: str) -> bool:
    role = get_current_role()
    if not role:
        return False
    return module in ROLE_PERMISSIONS.get(role, [])


def require_auth():
    if not st.session_state.get("authenticated"):
        st.switch_page("pages/0_Login.py")
