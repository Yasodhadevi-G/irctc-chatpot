
import streamlit as st
from google import genai
import time

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="IRCTC AI Chatbot",
    page_icon="🚆",
    layout="wide"
)

# -----------------------------------
# GEMINI API CONFIGURATION
# -----------------------------------

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    st.error(
        "Gemini API key not found. "
        "Please add GEMINI_API_KEY in Streamlit Secrets."
    )
    st.stop()

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-2.5-flash"

# -----------------------------------
# LOAD KNOWLEDGE BASE
# -----------------------------------

try:
    with open(
        "irctc document.txt",
        "r",
        encoding="utf-8"
    ) as file:
        knowledge_base = file.read()

except FileNotFoundError:
    knowledge_base = """
    You are an IRCTC customer support assistant.

    You can help users with:
    - Train ticket booking
    - PNR status information
    - Tatkal booking
    - Ticket cancellation
    - Refund information
    - Train travel guidelines
    - Railway-related questions

    Important:
    - Do not invent train timings or PNR status.
    - Do not claim to access live railway information.
    - Direct users to the official IRCTC website
      for real-time information.
    """

# -----------------------------------
# CUSTOM CSS
# -----------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0e1117;
    color: white;
}

header {
    visibility: hidden;
}

.main-title {
    text-align: center;
    font-size: 35px;
    font-weight: bold;
    color: #00c6ff;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    color: #b0b0b0;
    margin-bottom: 30px;
}

.stChatMessage {
    background-color: #1c212b;
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 10px;
}

.stChatInput textarea {
    background-color: #1c212b;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------------
# SESSION STATE
# -----------------------------------

if "chats" not in st.session_state:
    st.session_state.chats = {
        "Chat 1": []
    }

if "current_chat" not in st.session_state:
    st.session_state.current_chat = "Chat 1"

# -----------------------------------
# SIDEBAR
# -----------------------------------

with st.sidebar:

    st.title("🚆 IRCTC Assistant")

    st.write("Your railway travel assistant")

    if st.button("➕ New Chat", use_container_width=True):

        count = len(st.session_state.chats) + 1
        chat_name = f"Chat {count}"

        while chat_name in st.session_state.chats:
            count += 1
            chat_name = f"Chat {count}"

        st.session_state.chats[chat_name] = []
        st.session_state.current_chat = chat_name

        st.rerun()

    st.divider()

    st.subheader("💬 Chat History")

    for chat_name in list(st.session_state.chats.keys()):

        if st.button(
            chat_name,
            key=f"select_{chat_name}",
            use_container_width=True
        ):
            st.session_state.current_chat = chat_name
            st.rerun()

    st.divider()

    if st.button("🗑️ Clear Current Chat", use_container_width=True):
        st.session_state.chats[
            st.session_state.current_chat
        ] = []
        st.rerun()

    if st.button("❌ Delete Current Chat", use_container_width=True):

        current = st.session_state.current_chat

        if len(st.session_state.chats) > 1:
            del st.session_state.chats[current]

            st.session_state.current_chat = next(
                iter(st.session_state.chats)
            )

        else:
            st.session_state.chats[current] = []

        st.rerun()

# -----------------------------------
# MAIN HEADER
# -----------------------------------

st.markdown(
    '<div class="main-title">🚆 IRCTC AI CHATBOT</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Ask anything about Indian Railway services'
    '</div>',
    unsafe_allow_html=True
)

# -----------------------------------
# SYSTEM PROMPT
# -----------------------------------

SYSTEM_PROMPT = f"""
You are a helpful and friendly IRCTC AI Chatbot.

Your job is to answer questions related to
Indian Railways and IRCTC services.

Use the following knowledge base:

{knowledge_base}

Instructions:

1. Answer in simple and understandable language.
2. Help with ticket booking and cancellation.
3. Explain Tatkal booking procedures.
4. Explain refund policies when reliable information is available.
5. Never invent PNR status or live train information.
6. Never claim that a ticket has been booked or cancelled.
7. For live information, direct users to:
   https://www.irctc.co.in/
8. If a question is unrelated to railway services,
   politely guide the user back to railway-related topics.
"""

# -----------------------------------
# GENERATE GEMINI RESPONSE
# -----------------------------------

def generate_reply(chat_history, user_message):

    conversation = []

    for message in chat_history:
        conversation.append({
            "role": message["role"],
            "parts": [{"text": message["content"]}]
        })

    conversation.append({
        "role": "user",
        "parts": [{"text": user_message}]
    })

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=conversation,
        config={
            "system_instruction": SYSTEM_PROMPT,
            "temperature": 0.5
        }
    )

    if response.text:
        return response.text

    return "Sorry, I could not generate a response. Please try again."

# -----------------------------------
# STREAM RESPONSE
# -----------------------------------

def stream_text(text):

    placeholder = st.empty()
    displayed_text = ""

    for word in text.split(" "):
        displayed_text += word + " "
        placeholder.markdown(displayed_text + "▌")
        time.sleep(0.02)

    placeholder.markdown(displayed_text)

# -----------------------------------
# DISPLAY CHAT HISTORY
# -----------------------------------

current_messages = st.session_state.chats[
    st.session_state.current_chat
]

for message in current_messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------------------
# CHAT INPUT
# -----------------------------------

user_input = st.chat_input(
    "Ask your IRCTC question here..."
)

if user_input:

    # Display user message
    current_messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner("Generating response..."):

            try:
                answer = generate_reply(
                    current_messages[:-1],
                    user_input
                )

            except Exception as error:
                answer = (
                    "Sorry, something went wrong while "
                    "generating the response. Please try again. "
                    f"\n\nError: `{error}`"
                )

        stream_text(answer)

    # Save assistant response
    current_messages.append({
        "role": "assistant",
        "content": answer
    })

# -----------------------------------
# FOOTER
# -----------------------------------

st.markdown("---")

st.markdown(
    "<center>🚆 IRCTC AI Chatbot | Powered by Google Gemini</center>",
    unsafe_allow_html=True
)
