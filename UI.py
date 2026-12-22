import streamlit as st
import requests

st.set_page_config(page_title="Enterprise AI Support Agent", page_icon="🤖", layout="centered")

API_URL = "http://127.0.0.1:8000"

with st.sidebar:
    st.title("🤖 Enterprise AI")
    st.write("AI Support Agent")
    st.divider()
    st.write("**Try these:**")
    if st.button("What is your refund policy?"):
        st.session_state.question = "What is your refund policy?"
    if st.button("What is your shipping policy?"):
        st.session_state.question = "What is your shipping policy?"
    if st.button("What is your warranty policy?"):
        st.session_state.question = "What is your warranty policy?"
    st.divider()
    st.caption("FastAPI + Gemini + n8n")

st.title("💬 Enterprise AI Support Agent")
st.caption("Ask anything about Refund, Shipping & Warranty")

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({"role": "assistant", "content": "Hi! 👋 Main aapki kya madad kar sakti hun? Refund, Shipping ya Warranty ke baare me poochein."})

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

question = st.chat_input("Apna sawal likhein...")

if "question" in st.session_state and st.session_state.question:
    question = st.session_state.question
    st.session_state.question = ""

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Soch rahi hun..."):
            try:
                res = requests.post(f"{API_URL}/ask?question={question}", timeout=30)
                data = res.json()
                answer = data.get("answer", "Sorry, answer nahi mila.")
                source = data.get("source", "")
                ticket = data.get("ticket_created", False)
                st.write(answer)
                if source:
                    st.caption(f"📄 Source: {source}")
                if ticket:
                    st.warning("🎫 Ticket create kar diya gaya hai.")
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except Exception:
                st.error("Server band hai! Pehle `uvicorn main:app --reload` chalao.")