import streamlit as st
import os
import google.generativeai as genai

# 1. Page Configuration
st.set_page_config(
    page_title="Turacoz SEO Suite",
    page_icon="🚀",
    layout="wide"
)

# 2. Main Header
st.title("🚀 Turacoz Strategic Intelligence Suite")
st.markdown("### 🧠 AI Command Center for SEO & Content Operations")
st.markdown("---")

# 3. GLOBAL SETTINGS (Sidebar)
st.sidebar.header("⚙️ Global Configuration")

if "GEMINI_API_KEY" not in st.session_state:
    st.session_state["GEMINI_API_KEY"] = ""
if "GOOGLE_API_KEY" not in st.session_state:
    st.session_state["GOOGLE_API_KEY"] = ""
if "GOOGLE_CX_ID" not in st.session_state:
    st.session_state["GOOGLE_CX_ID"] = ""
if "GEMINI_MODEL_NAME" not in st.session_state:
    st.session_state["GEMINI_MODEL_NAME"] = "gemini-2.5-flash"

st.sidebar.info("🔐 Enter Keys once. They persist across all tools.")

gemini_input = st.sidebar.text_input("Gemini API Key:", value=st.session_state["GEMINI_API_KEY"], type="password")
google_input = st.sidebar.text_input("Google Search API Key:", value=st.session_state["GOOGLE_API_KEY"], type="password")
cx_input = st.sidebar.text_input("Search Engine ID (CX):", value=st.session_state["GOOGLE_CX_ID"])

st.sidebar.markdown("---")
st.sidebar.subheader("🤖 AI Core")
model_input = st.sidebar.text_input("Model Name:", value=st.session_state["GEMINI_MODEL_NAME"], help="Standard: gemini-2.5-flash")

if st.sidebar.button("💾 Save System Configuration"):
    st.session_state["GEMINI_API_KEY"] = gemini_input
    st.session_state["GOOGLE_API_KEY"] = google_input
    st.session_state["GOOGLE_CX_ID"] = cx_input
    st.session_state["GEMINI_MODEL_NAME"] = model_input
    
    os.environ["GEMINI_API_KEY"] = gemini_input
    os.environ["GOOGLE_API_KEY"] = google_input
    os.environ["GOOGLE_CX_ID"] = cx_input
    
    st.sidebar.success("✅ System Online & Ready")

if st.session_state["GEMINI_API_KEY"]:
    st.sidebar.caption(f"🟢 Active Model: {st.session_state['GEMINI_MODEL_NAME']}")
else:
    st.sidebar.caption("🔴 System Offline (Keys Missing)")

# 4. DASHBOARD GRID LAYOUT (Exact Manager Terminology)
col1, col2 = st.columns([1, 1])

# --- LEFT COLUMN: CORE STRATEGY ---
with col1:
    st.markdown("### 🏗️ Strategy & Production")
    
    # On-Page Audit (Still needed for strategy)
    with st.expander("📊 On-Page Audit (Strategic)", expanded=True):
        st.markdown("**Mission:** Competitor Gap Analysis & Keyword Strategy.")

    # 1. Guest Posting
    with st.expander("📧 Guest Posting", expanded=True):
        st.markdown("**Task:** Find sites & write pitch emails for backlinks.")
        
    # 2. Article & Blog Submission (Combined Tool)
    st.info("""
    **📝 Article Submission & Blog Posting**
    
    **Task:** Generate high-quality content with Citations & References.
    - **Mode A:** Article Submission (Long Form)
    - **Mode B:** Blog Posting (Short Form)
    """)

# --- RIGHT COLUMN: DISTRIBUTION & ENGAGEMENT ---
with col2:
    st.markdown("### 📢 Distribution & Engagement")

    # 3. Microblog Submission
    with st.expander("🐦 Microblog Submission", expanded=False):
        st.markdown("**Task:** Repurpose content for LinkedIn, Twitter, & Instagram.")

    # 4. Social Bookmarking
    with st.expander("🔖 Social Bookmarking", expanded=False):
        st.markdown("**Task:** Generate Titles/Tags for Reddit, Scoop.it, Diigo.")

    # 5. Q and A
    with st.expander("❓ Q and A", expanded=False):
        st.markdown("**Task:** Answer questions on Quora, Reddit, & Forums.")

    # 6. Blog Commenting
    with st.expander("💬 Blog Commenting", expanded=False):
        st.markdown("**Task:** Write value-adding comments on external blogs.")
    
    # 7. Classified Ads Posting
    with st.expander("📢 Classified Ads Posting", expanded=False):
        st.markdown("**Task:** Write ad copy for Gumtree/Craigslist.")

    # 8. Banner Submission
    with st.expander("🖼️ Banner Submission", expanded=False):
        st.markdown("**Task:** Create Headlines/Slogans for display ads.")
        
# 5. Footer
st.markdown("---")
st.success("✅ **System Status:** All 9 Modules Active.")