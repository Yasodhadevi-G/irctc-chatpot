import streamlit as st
from google import genai
 
# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="IRCTC Support", page_icon="🚆", layout="centered")
st.title("🚆 IRCTC Customer Support")
st.caption("Ask me anything about your booking, cancellation, refunds, and more.")
 
# ── API client ───────────────────────────────────────────────────────────────
API_KEY = "AIzaSyD3_H4rgdUqZVU1_Fg1tefyyir7bPHaGTg"   # <-- paste your key here
client = genai.Client(api_key=API_KEY)
 
# ── Knowledge base ───────────────────────────────────────────────────────────
with open("irctc document.txt", "r") as f:
    kb = f.read()
 
SYSTEM_PROMPT = f"""
You are an IRCTC Customer Care executive. Your job is to provide answers to 
questions asked by customers. Answer politely and helpfully. If a question is 
outside the knowledge base, say you don't have that information. Only refer to 
the knowledge base below to provide responses.
 
{kb}
"""
 
# ── Session state for chat history ───────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []   # list of {"role": ..., "content": ...}
 
# ── Render existing messages ──────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
 
# ── Chat input ────────────────────────────────────────────────────────────────
user_input = st.chat_input("Type your question here...")
 
if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)
 
    # Build conversation contents for Gemini
    contents = [SYSTEM_PROMPT + "\n\nConversation so far:"]
    for msg in st.session_state.messages[:-1]:   # history before current input
        role_label = "Customer" if msg["role"] == "user" else "Agent"
        contents[0] += f"\n{role_label}: {msg['content']}"
    contents[0] += f"\nCustomer: {user_input}\nAgent:"
 
    # Call Gemini
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=contents[0],
            )
            reply = response.text.strip()
        st.write(reply)
 
    st.session_state.messages.append({"role": "assistant", "content": reply})
