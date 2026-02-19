import streamlit as st
import google.generativeai as genai
import trafilatura
import requests
from bs4 import BeautifulSoup
import time

# ==========================================
# 1. DYNAMIC SEARCH (SERPER.AI)
# ==========================================
def search_serper(query, api_key):
    """Bypasses Google CSE restrictions. Searches the LIVE web."""
    url = "https://google.serper.dev/search"
    payload = {"q": query, "gl": "in"} # Targeted for India
    headers = {'X-API-KEY': api_key, 'Content-Type': 'application/json'}
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get('organic', [])
    except Exception as e:
        st.error(f"❌ Search Error: {e}")
        return []

# ==========================================
# 2. CONTENT SCRAPER (QUOTA PROTECTOR)
# ==========================================
def get_content(url):
    """Limits text to 2000 chars to avoid Gemini Quota crashes."""
    try:
        downloaded = trafilatura.fetch_url(url)
        text = trafilatura.extract(downloaded) if downloaded else ""
        return text[:2000] # The "Squeeze"
    except:
        return ""

# ==========================================
# 3. MAIN INTERFACE
# ==========================================
st.set_page_config(page_title="Turacoz Audit Tester", layout="wide")
st.title("🚀 Standalone Dynamic Audit")
st.markdown("This tool uses **Serper.ai** for live web scanning.")

# Sidebar for Keys
with st.sidebar:
    st.header("🔑 API Keys")
    serper_key = st.text_input("Serper API Key", type="password")
    gemini_key = st.text_input("Gemini API Key", type="password")
    st.info("Get Serper key at serper.dev")

# Inputs
col1, col2 = st.columns(2)
with col1:
    my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
with col2:
    keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")

if st.button("🚀 Run Dynamic Audit", type="primary"):
    if not serper_key or not gemini_key:
        st.warning("Please enter both API keys in the sidebar.")
    else:
        with st.status("🕵️ Agent is analyzing the LIVE market...", expanded=True) as status:
            
            # --- PHASE 1: SEARCH ---
            status.write("1️⃣ Identifying top-ranking competitors...")
            results = search_serper(keyword, serper_key)
            
            if not results:
                st.error("No results found. Check your Serper API key.")
                st.stop()

            # --- PHASE 2: SCRAPE ---
            status.write("2️⃣ Extracting competitor intelligence...")
            comp_context = ""
            for res in results[:3]: # Analyze top 3
                status.write(f"  • Scraping: {res['title']}...")
                text = get_content(res['url'])
                comp_context += f"\n--- Competitor: {res['title']} ---\n{text}\n"

            # --- PHASE 3: GENERATE ---
            status.write("3️⃣ Consulting Gemini 1.5 Flash...")
            try:
                genai.configure(api_key=gemini_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                # Report Generation
                prompt = f"""
                Act as Sarayu, Senior SEO Lead. 
                Compare {my_url} against these live competitors for '{keyword}':
                {comp_context}
                
                Output:
                1. The Verdict (Why they rank higher)
                2. Technical changes for our page
                3. Keyword Gap Table
                """
                response = model.generate_content(prompt)
                
                status.update(label="Analysis Complete!", state="complete")
                
                # Results Display
                st.subheader("📊 Strategic Audit Report")
                st.markdown(response.text)
                
                # Cooldown for Social Post
                st.info("🕒 10-second cooldown for Quota safety...")
                time.sleep(10)
                
                social_prompt = f"Convert this audit into a viral LinkedIn post. Content: {response.text[:1000]}"
                social_post = model.generate_content(social_prompt).text
                
                st.subheader("🟦 LinkedIn Post Draft")
                st.code(social_post)

            except Exception as e:
                st.error(f"AI Error: {e}")