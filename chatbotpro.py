import os
import time
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv, find_dotenv


load_dotenv(find_dotenv(), override=True)
mykey = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=mykey)


st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="centered")


st.markdown("""
    <style>
    .chat-message {
        padding: 12px 16px;
        border-radius: 18px;
        margin: 8px;
        max-width: 75%;
        word-wrap: break-word;
        font-size: 16px;
        line-height: 1.4;
    }
    .user {
        background-color: #4fa3f7;
        color: white;
        margin-left: auto;
        text-align: right;
        border-bottom-right-radius: 4px;
    }
    .bot {
        background-color: #9b59b6;
        color: white;
        margin-right: auto;
        text-align: left;
        border-bottom-left-radius: 4px;
    }
    .chat-container {
        background: linear-gradient(to right, #fbc2eb, #a6c1ee);
        padding: 15px;
        border-radius: 20px;
    }
    </style>
""", unsafe_allow_html=True)


if "messages" not in st.session_state:
    st.session_state["messages"] = []


st.title("🤖 AI Chatbot")
st.caption("Powered by Gemini 2.5 Flash ⚡")


col1, col2 = st.columns([4,1])
with col1:
    user_input = st.text_input("Type your message:", "")
with col2:
    clear = st.button("🗑️ Clear Chat")

if clear:
    st.session_state["messages"] = []
    st.rerun()



if st.button("SEND") and user_input.strip():
    
    st.session_state["messages"].append({"role": "user", "text": user_input})

    
    model = genai.GenerativeModel("gemini-2.5-flash")

    bot_reply = ""
    try:
        response = model.generate_content(user_input)
        bot_reply = response.candidates[0].content.parts[0].text
    except Exception as e:
        if "429" in str(e):
            bot_reply = "⚠️ Rate limit hit! Waiting 45s..."
            st.session_state["messages"].append({"role": "bot", "text": bot_reply})
            st.experimental_rerun()

           
            time.sleep(45)
            try:
                response = model.generate_content(user_input)
                bot_reply = response.candidates[0].content.parts[0].text
            except Exception as e2:
                bot_reply = f"⚠️ Error after retry: {e2}"
        else:
            bot_reply = f"⚠️ Error: {e}"

    
    st.session_state["messages"].append({"role": "bot", "text": bot_reply})


st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
for msg in st.session_state["messages"]:
    role_class = "user" if msg["role"] == "user" else "bot"
    st.markdown(f"<div class='chat-message {role_class}'>{msg['text']}</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)
