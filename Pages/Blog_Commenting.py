import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="Blog Commenter", page_icon="💬", layout="wide")
st.title("💬 Smart Blog Commenter")
st.markdown("### Solves: Item #7 (Blog Commenting Strategy)")

# --- 1. SETUP ---
if "GEMINI_API_KEY" in st.session_state:
    genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
else:
    st.error("⚠️ API Key missing.")
    st.stop()

# --- 2. INPUTS ---
article_context = st.text_area("Paste the Blog Post content (or summary) here:", height=200, placeholder="Paste the text of the article you want to comment on...")
author_name = st.text_input("The Author's Name (if known):", placeholder="e.g. Dr. Smith")

# --- 3. GENERATION ---
if st.button("🚀 Generate Comments"):
    if not article_context:
        st.warning("Please paste the blog content.")
    else:
        prompt = f"""
        ACT AS: A professional reader and industry peer.
        TASK: Write 3 different comments to leave on this blog post.
        CONTEXT: {article_context}
        AUTHOR: {author_name}
        
        INSTRUCTIONS:
        - Option 1: Appreciative & Specific (Compliment a specific point).
        - Option 2: Add Value (Add a new fact or perspective).
        - Option 3: Question (Ask a smart question to start a conversation).
        - NEVER sound like a bot. Be human and professional.
        """
        
        with st.spinner("Drafting comments..."):
            model = genai.GenerativeModel('gemini-2.5-flash')
            response = model.generate_content(prompt)
            st.success("✅ Comments Generated!")
            st.markdown(response.text)