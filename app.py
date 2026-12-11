<<<<<<< HEAD
import os
import sqlite3
import uuid

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def _load_secrets_into_env():
    # Streamlit Cloud par keys st.secrets mein hoti hain. Local par secrets.toml nahi hoti, to error ignore karte hain
    try:
        secrets = st.secrets
        for key in [
            "GOOGLE_API_KEY",
            "GROQ_API_KEY",
            "LANGSMITH_API_KEY",
            "LANGSMITH_TRACING",
            "LANGSMITH_PROJECT",
            "SHOW_DB_VIEWER",
        ]:
            if key not in os.environ and key in secrets:
                os.environ[key] = str(secrets[key])
    except Exception:
        pass


_load_secrets_into_env()

from database.db import DB_PATH  # noqa: E402
from main import build_app, process_question  # noqa: E402

WELCOME_MESSAGE = (
    "Assalam o alaikum! Hamare restaurant mein aap ka khush aamdeed hai. "
    "Main aap ka order assistant hoon. Aap menu dekh sakte hain, order kar sakte hain, "
    "order ka status check kar sakte hain, ya hamari policies ke bare mein pooch sakte hain. "
    "Aap aaj kya pasand karen ge?"
)

st.set_page_config(page_title="Restaurant Order Assistant", page_icon="🍽️")
st.title("🍽️ Restaurant Order Assistant")
st.caption("Menu dekhein, order karein, order status check karein, ya restaurant policy puchein.")


@st.cache_resource
def get_agent():
    # Database, FAISS indexes aur agent ek hi baar bante hain
    return build_app()


agent = get_agent()

if "thread_id" not in st.session_state:
    st.session_state.thread_id = f"web-{uuid.uuid4()}"
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Apna sawal likhein...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Soch raha hoon..."):
            try:
                result = process_question(agent, prompt, thread_id=st.session_state.thread_id)
                answer = result["answer"]
            except Exception as exc:
                answer = f"Error: {type(exc).__name__}: {exc}"
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})

SHOW_DB_VIEWER = os.getenv("SHOW_DB_VIEWER", "false").lower() == "true"

if SHOW_DB_VIEWER:
    with st.expander("📊 Live Database Records (Owner View)", expanded=True):
        if st.button("Refresh Data"):
            st.rerun()
        try:
            conn = sqlite3.connect(DB_PATH)
            df = pd.read_sql_query("""
                SELECT o.id AS order_id,
                       c.name AS customer_name,
                       c.phone AS customer_phone,
                       c.location AS customer_location,
                       p.name AS product_name,
                       o.quantity,
                       o.total,
                       o.payment_method,
                       o.status,
                       o.tracking_status
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                JOIN products p ON o.product_id = p.id
                ORDER BY o.id DESC
            """, conn)
            conn.close()
            st.dataframe(df, use_container_width=True)
        except Exception as e:
=======
import os
import sqlite3
import uuid

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def _load_secrets_into_env():
    # Streamlit Cloud par keys st.secrets mein hoti hain. Local par secrets.toml nahi hoti, to error ignore karte hain
    try:
        secrets = st.secrets
        for key in [
            "GOOGLE_API_KEY",
            "GROQ_API_KEY",
            "LANGSMITH_API_KEY",
            "LANGSMITH_TRACING",
            "LANGSMITH_PROJECT",
            "SHOW_DB_VIEWER",
        ]:
            if key not in os.environ and key in secrets:
                os.environ[key] = str(secrets[key])
    except Exception:
        pass


_load_secrets_into_env()

from database.db import DB_PATH  # noqa: E402
from main import build_app, process_question  # noqa: E402

WELCOME_MESSAGE = (
    "Assalam o alaikum! Hamare restaurant mein aap ka khush aamdeed hai. "
    "Main aap ka order assistant hoon. Aap menu dekh sakte hain, order kar sakte hain, "
    "order ka status check kar sakte hain, ya hamari policies ke bare mein pooch sakte hain. "
    "Aap aaj kya pasand karen ge?"
)

st.set_page_config(page_title="Restaurant Order Assistant", page_icon="🍽️")
st.title("🍽️ Restaurant Order Assistant")
st.caption("Menu dekhein, order karein, order status check karein, ya restaurant policy puchein.")


@st.cache_resource
def get_agent():
    # Database, FAISS indexes aur agent ek hi baar bante hain
    return build_app()


agent = get_agent()

if "thread_id" not in st.session_state:
    st.session_state.thread_id = f"web-{uuid.uuid4()}"
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Apna sawal likhein...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Soch raha hoon..."):
            try:
                result = process_question(agent, prompt, thread_id=st.session_state.thread_id)
                answer = result["answer"]
            except Exception as exc:
                answer = f"Error: {type(exc).__name__}: {exc}"
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})

SHOW_DB_VIEWER = os.getenv("SHOW_DB_VIEWER", "false").lower() == "true"

if SHOW_DB_VIEWER:
    with st.expander("📊 Live Database Records (Owner View)", expanded=True):
        if st.button("Refresh Data"):
            st.rerun()
        try:
            conn = sqlite3.connect(DB_PATH)
            df = pd.read_sql_query("""
                SELECT o.id AS order_id,
                       c.name AS customer_name,
                       c.phone AS customer_phone,
                       c.location AS customer_location,
                       p.name AS product_name,
                       o.quantity,
                       o.total,
                       o.payment_method,
                       o.status,
                       o.tracking_status
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                JOIN products p ON o.product_id = p.id
                ORDER BY o.id DESC
            """, conn)
            conn.close()
            st.dataframe(df, use_container_width=True)
        except Exception as e:
>>>>>>> 6d183189199c5f407ddf60c59a232f870570358e
            st.info(f"Abhi data show nahi ho raha: {e}")