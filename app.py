"""Streamlit chat UI.  Run: streamlit run app.py"""
import streamlit as st
import rag

st.set_page_config(page_title="Handbook Assistant", page_icon="🎓")
st.title("🎓 University Handbook Assistant")
st.caption("Ask about policies, courses and student services. Answers are grounded in the handbook documents.")

with st.sidebar:
    st.header("Controls")
    if st.button("Rebuild document index"):
        with st.spinner("Indexing..."):
            n = rag.build_index()
        st.success(f"Indexed {n} chunks")
    st.markdown("**Try:**\n- What is the late submission penalty?\n- What GPA do I get with A in a 3-credit and B+ in a 4-credit course?\n- When does the library close on Friday?\n- Who won the World Cup? *(out of scope)*")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            with st.expander("Sources"):
                for s in m["sources"]:
                    st.markdown(f"**{s['source']}** (similarity {s['score']})\n\n> {s['text']}")
        if m.get("tools"):
            with st.expander("Tools used"):
                st.json(m["tools"])

if q := st.chat_input("Ask a question..."):
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
    st.session_state.messages.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Searching handbook..."):
            try:
                text, hits, tools = rag.answer(q, history)
            except Exception as e:
                text, hits, tools = f"Error: {e}", [], []
        st.markdown(text)
        if hits:
            with st.expander("Sources"):
                for s in hits:
                    st.markdown(f"**{s['source']}** (similarity {s['score']})\n\n> {s['text']}")
        if tools:
            with st.expander("Tools used"):
                st.json(tools)
    st.session_state.messages.append({"role": "assistant", "content": text, "sources": hits, "tools": tools})
