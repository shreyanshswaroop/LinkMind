import asyncio
import datetime
import time
import uuid

import streamlit as st
from langchain_core.prompts import ChatPromptTemplate

from agents.agent import rag_agent


PROMPT_TEMPLATE = """Give a detailed answer to the question and explain it clearly.
If you do not know the answer after using the available tools, say so.
Provide sources when possible.
Current date and time: {current_time}
Question: {question}"""

SUGGESTIONS = [
    ("✎  Explain", "Explain how vector databases work in simple terms."),
    ("⌕  Research", "What are the latest developments in AI? Cite sources."),
    ("◇  Compare", "Compare RAG and fine-tuning with practical examples."),
    ("↗  Summarize", "Summarize the main ideas from a webpage I share with you."),
]

STYLES = """
<style>
  .stApp, [data-testid="stAppViewContainer"] { background: #191918; color: #f2f0ea; }
  [data-testid="stHeader"] { background: #191918; }
  [data-testid="stSidebar"] { background: #222220; border-right: 1px solid #353431; }
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #d5d1cb; }
  [data-testid="stSidebar"] button { width: 100%; text-align: left; justify-content: flex-start; border-radius: 9px; }
  [data-testid="stSidebar"] button[kind="primary"] { background: #3b3a37; border-color: #3b3a37; color: #f2f0ea; }
  [data-testid="stSidebar"] button[kind="secondary"] { background: transparent; border-color: transparent; color: #d5d1cb; }
  [data-testid="stSidebar"] button[kind="secondary"]:hover { background: #31302d; }
  [data-testid="stSidebar"] input { background: transparent; color: #f2f0ea; }
  .block-container { max-width: 800px; padding-top: 2rem; padding-bottom: 8rem; }
  .lm-header { display: flex; align-items: center; justify-content: space-between; padding: 0 0 1.2rem; border-bottom: 1px solid #343431; margin-bottom: 1.5rem; }
  .lm-brand { font-family: Georgia, serif; font-size: 1.5rem; letter-spacing: -.03em; }
  .lm-model { color: #9c9993; font-size: .82rem; }
  .lm-sidebar-title { font-family: Georgia, serif; font-size: 1.55rem; padding: .2rem 0 1.1rem; color: #f2f0ea; }
  .lm-sidebar-title span { color: #6d9cff; font-family: sans-serif; margin-right: .35rem; }
  .lm-sidebar-label { color: #9c9993; font-size: .73rem; font-weight: 650; margin: 1.8rem 0 .55rem; text-transform: uppercase; letter-spacing: .07em; }
  .lm-sidebar-footer { color: #8e8c86; font-size: .78rem; padding-top: 1rem; border-top: 1px solid #383733; margin-top: 1.8rem; }
  .lm-welcome { text-align: center; padding: clamp(5rem, 21vh, 14rem) 0 1.8rem; }
  .lm-welcome h1 { font-family: Georgia, 'Times New Roman', serif; font-size: clamp(2.35rem, 5vw, 3.25rem); font-weight: 400; letter-spacing: -.045em; margin: 0; }
  .lm-welcome h1 span { color: #6d9cff; font-family: sans-serif; font-size: .9em; margin-right: .3rem; }
  div[data-testid="stForm"] { background: #2b2b29; border: 1px solid #45443f; border-radius: 18px; padding: .5rem .8rem .65rem; box-shadow: 0 14px 40px #0002; }
  div[data-testid="stForm"] textarea { background: transparent; color: #f2f0ea; border: 0; box-shadow: none; resize: none; }
  div[data-testid="stForm"] textarea:focus { border: 0; box-shadow: none; }
  div[data-testid="stForm"] [data-testid="stTextArea"] > div { border: 0; background: transparent; }
  div[data-testid="stForm"] [data-testid="stFormSubmitButton"] button { background: #6d9cff; border-color: #6d9cff; color: #191918; border-radius: 11px; font-weight: 700; }
  div[data-testid="stForm"] [data-testid="stFormSubmitButton"] button:hover { background: #8bb0ff; border-color: #8bb0ff; }
  .lm-composer-hint { color: #9e9b96; font-size: .76rem; padding-top: .45rem; }
  div[data-testid="stForm"] + div { margin-top: .8rem; }
  div[data-testid="stChatMessage"] { background: transparent; border: 0; padding: .8rem .15rem; }
  div[data-testid="stChatMessage"] [data-testid="stChatMessageAvatarAssistant"] { background: #6d9cff; color: #191918; }
  div[data-testid="stChatMessage"] [data-testid="stChatMessageAvatarUser"] { background: #383834; color: #f2f0ea; }
  div[data-testid="stChatInput"] { max-width: 800px; margin: auto; }
  div[data-testid="stChatInput"] > div { background: #2b2b29; border: 1px solid #45443f; border-radius: 18px; }
  div[data-testid="stChatInput"] textarea { color: #f2f0ea; }
  div[data-testid="stChatInput"] textarea::placeholder { color: #99968f; }
  .lm-chip-row { color: #9e9b96; font-size: .75rem; text-align: center; margin: 1.4rem 0 .3rem; }
  div[data-testid="stHorizontalBlock"] button { border-radius: 10px; }
  @media (max-width: 640px) { .block-container { padding-top: 1rem; } .lm-welcome { padding-top: 5rem; } .lm-model { display: none; } }
</style>
"""


def new_chat():
    chat_id = str(uuid.uuid4())
    st.session_state.chats[chat_id] = {"title": "New chat", "messages": []}
    st.session_state.active_chat = chat_id


def init_chats():
    if "chats" not in st.session_state:
        st.session_state.chats = {}
        # Keep a conversation started before this interface was loaded.
        if st.session_state.get("messages"):
            chat_id = st.session_state.get("thread_id", str(uuid.uuid4()))
            messages = st.session_state.messages
            first_question = next((m["content"] for m in messages if m["role"] == "user"), "New chat")
            st.session_state.chats[chat_id] = {"title": first_question[:34], "messages": messages}
            st.session_state.active_chat = chat_id
    if st.session_state.get("active_chat") not in st.session_state.chats:
        new_chat()


@st.dialog("Something went wrong")
def error_fallback(error):
    st.error(str(error))
    if st.button("Start a new chat"):
        new_chat()
        st.rerun()


def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="lm-sidebar-title"><span>✳</span> LinkMind</div>', unsafe_allow_html=True)
        if st.button("＋  New chat", type="primary", use_container_width=True):
            new_chat()
            st.rerun()
        search = st.text_input("Search chats", placeholder="⌕  Search chats", label_visibility="collapsed")
        st.markdown('<div class="lm-sidebar-label">Recent chats</div>', unsafe_allow_html=True)
        for chat_id, chat in reversed(list(st.session_state.chats.items())):
            if not chat["messages"] or search.lower() not in chat["title"].lower():
                continue
            if st.button(chat["title"], key=f"chat_{chat_id}", use_container_width=True):
                st.session_state.active_chat = chat_id
                st.rerun()
        st.markdown('<div class="lm-sidebar-footer">LinkMind · Local session</div>', unsafe_allow_html=True)


def render_welcome():
    st.markdown(
        '<div class="lm-welcome"><h1><span>✳</span> Let’s explore</h1></div>',
        unsafe_allow_html=True,
    )
    with st.form("welcome_composer", clear_on_submit=True):
        question = st.text_area(
            "Message LinkMind",
            placeholder="How can I help you today?",
            label_visibility="collapsed",
            height=92,
        )
        hint, send = st.columns([5, 1])
        with hint:
            st.markdown('<div class="lm-composer-hint">Search the web · Read pages · Explore ideas</div>', unsafe_allow_html=True)
        with send:
            submitted = st.form_submit_button("Send ↗", use_container_width=True)
    if submitted and question.strip():
        return question.strip()
    st.markdown('<div class="lm-chip-row">Or start with an idea</div>', unsafe_allow_html=True)
    columns = st.columns(4)
    for index, (label, suggestion) in enumerate(SUGGESTIONS):
        with columns[index]:
            if st.button(label, key=f"suggestion_{index}", help=suggestion, use_container_width=True):
                return suggestion
    return None


def answer_question(question, chat_id):
    query = ChatPromptTemplate.from_template(PROMPT_TEMPLATE).format(
        current_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        question=question,
    )
    response = asyncio.run(
        rag_agent.ainvoke(
            {"messages": [{"role": "user", "content": query}]},
            config={"configurable": {"thread_id": chat_id}},
        )
    )
    return response["messages"][-1].text


def main():
    st.set_page_config(page_title="LinkMind", page_icon="✳", layout="wide", initial_sidebar_state="expanded")
    st.markdown(STYLES, unsafe_allow_html=True)
    init_chats()
    render_sidebar()

    chat_id = st.session_state.active_chat
    chat = st.session_state.chats[chat_id]
    if chat["messages"]:
        st.markdown(
            '<div class="lm-header"><div class="lm-brand">LinkMind</div>'
            '<div class="lm-model">AI research assistant</div></div>',
            unsafe_allow_html=True,
        )
    suggestion = render_welcome() if not chat["messages"] else None
    for message in chat["messages"]:
        with st.chat_message(message["role"], avatar="✳" if message["role"] == "assistant" else None):
            st.markdown(message["content"])

    question = suggestion if not chat["messages"] else st.chat_input("Message LinkMind...")
    if not question:
        return

    if not chat["messages"]:
        chat["title"] = question.strip()[:34] or "New chat"
    chat["messages"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="✳"):
        with st.spinner("Thinking...", show_time=True):
            started = time.time()
            succeeded = False
            try:
                answer = answer_question(question, chat_id)
                elapsed = round(time.time() - started)
                output = f"*Thought for {elapsed} seconds*\n\n{answer}"
                succeeded = True
            except Exception as error:
                output = "I couldn't complete that request. Please try again."
                error_fallback(error)
        st.markdown(output)
    chat["messages"].append({"role": "assistant", "content": output})
    if succeeded:
        st.rerun()


if __name__ == "__main__":
    main()
