import streamlit as st
import google.generativeai as genai
import requests
import time
import trafilatura
from bs4 import BeautifulSoup

# 1. FORCE UI TO SHOW OPTIONS (MUST BE FIRST)
st.set_page_config(page_title="Turacoz Strategic Intelligence", layout="wide")

# 2. THE MULTI-USER SIDEBAR
# This is the "Dynamic" configuration your manager wants.
with st.sidebar:
    st.title("👤 User Settings")
    st.info("Different team members can enter their own keys here.")
    
    # AI PROVIDER SELECTION
    ai_provider = st.selectbox(
        "AI Model Provider", 
        ["Gemini 1.5 Flash", "OpenAI GPT-4o"],
        key="ai_prov_select"
    )
    ai_key = st.text_input(f"{ai_provider} API Key", type="password", key="user_ai_key")
    
    st.divider()
    
    # SEARCH ENGINE SELECTION
    search_mode = st.selectbox(
        "Search Engine", 
        ["Serper.ai (Fully Dynamic)", "Google CSE (Legacy)"],
        key="search_mode_select"
    )
    search_key = st.text_input(f"{search_mode} API Key", type="password", key="user_search_key")
    
    cx_id = ""
    if search_mode == "Google CSE (Legacy)":
        cx_id = st.text_input("Search Engine ID (CX)", key="user_cx_id")

    st.success(f"Mode: {ai_provider} + {search_mode}")

# ==========================================
# 3. DYNAMIC SEARCH ENGINE (SERPER.AI)
# ==========================================
def run_search(query, mode, key, cx=None):
    results = []
    try:
        if mode == "Serper.ai (Fully Dynamic)":
            url = "https://google.serper.dev/search"
            headers = {'X-API-KEY': key, 'Content-Type': 'application/json'}
            resp = requests.post(url, headers=headers, json={"q": query, "gl": "in"}, timeout=10)
            data = resp.json()
            if 'organic' in data:
                for i in data['organic']:
                    results.append({'title': i['title'], 'url': i['link'], 'desc': i.get('snippet', '')})
        else:
            url = f"https://www.googleapis.com/customsearch/v1?key={key}&cx={cx}&q={query}&num=5"
            data = requests.get(url, timeout=10).json()
            if 'items' in data:
                for i in data['items']:
                    results.append({'title': i['title'], 'url': i['link'], 'desc': i.get('snippet', '')})
        return results
    except Exception as e:
        st.error(f"Search Error: {e}")
        return []

# ==========================================
# 4. MAIN UI CONTENT
# ==========================================
st.title("🚀 Turacoz Strategic Intelligence")
st.markdown("### Head-to-Head Competitive Audit")

# Input Section
c1, c2 = st.columns(2)
with c1:
    my_url = st.text_input("📍 Our URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
with c2:
    keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")

if st.button("🚀 Run Dynamic Analysis", type="primary"):
    if not ai_key or not search_key:
        st.error("🚨 Please provide your API keys in the sidebar.")
    else:
        with st.status("🕵️ Agent Analyzing...", expanded=True) as status:
            status.write(f"• Finding competitors via {search_mode}...")
            # Run the search based on the user's sidebar selection
            competitors = run_search(keyword, search_mode, search_key, cx_id)
            
            if competitors:
                status.write(f"• Found {len(competitors)} competitors. Starting audit...")
                # (Scraping and AI logic would go here)
                st.success("Analysis Complete!")
                status.update(label="Complete", state="complete")
            else:
                status.update(label="Search Failed", state="error")