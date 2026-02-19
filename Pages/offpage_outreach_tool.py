# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import time
# import os  # <--- Added to read keys from Home.py

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# st.set_page_config(page_title="Off-Page Outreach", page_icon="📧", layout="wide")

# st.title("🛡️ Phase 2: Context-Aware Outreach Agent")
# st.markdown("### 🎯 Competitor Backlink Intelligence & Guest Post Automation")
# st.info("Strategy: Analyze competitor backlinks and leverage Turacoz content to win Guest Posts.")

# # ------------------------------------------------------------------
# # 1. HELPER FUNCTIONS (Exact copy from your app.py)
# # ------------------------------------------------------------------

# def search_google_official(keyword, api_key, cx_id):
#     """Google Official Search"""
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         params = {
#             'key': api_key, 
#             'cx': cx_id, 
#             'q': keyword, 
#             'num': 10, 
#             'gl': 'in' 
#         }
#         data = requests.get(url, params=params).json()
#         results = []
#         if 'items' in data:
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "linkedin.com", "glassdoor.co.in", "facebook.com", "twitter.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if any(bad in link for bad in ignored): continue
#                 results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#         return results
#     except: return []

# def analyze_page_assets(url, keyword=""):
#     """Hybrid Scraper: Grabs Data for Context"""
#     if not url: return None
    
#     data = {"clean_text": "", "title_tag": "", "Word Count": 0}
    
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=10, verify=False)
        
#         soup = BeautifulSoup(response.content, 'html.parser')
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text if text else ""
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
#     except: pass
#     return data

# # ------------------------------------------------------------------
# # 2. SIDEBAR (Auto-Connect to Home.py)
# # ------------------------------------------------------------------
# with st.sidebar:
#     st.header("⚙️ Settings")
    
#     # Check Home.py keys first
#     default_gemini = os.getenv("GEMINI_API_KEY", "")
#     default_google = os.getenv("GOOGLE_API_KEY", "")
#     default_cx = os.getenv("GOOGLE_CX_ID", "")
    
#     gemini_key = st.text_input("Gemini API Key", value=default_gemini, type="password")
#     google_key = st.text_input("Google API Key", value=default_google, type="password")
#     google_cx = st.text_input("Search Engine ID (CX)", value=default_cx)

# # ------------------------------------------------------------------
# # 3. MAIN APP LOGIC (From your "Off-Page Outreach" section)
# # ------------------------------------------------------------------

# # 1. INPUTS
# c1, c2 = st.columns(2)
# with c1:
#     keyword = st.text_input("Context Keyword", "Medical Writing")
#     # NEW: We ask for OUR URL to use as context
#     my_ref_url = st.text_input("Our Reference URL (Turacoz Blog)", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2:
#     comp_domain = st.text_input("Competitor Domain (e.g., propharmagroup.com)", "propharmagroup.com")
    
# if st.button("🚀 Analyze Backlinks & Generate Pitches", type="primary"):
#     if not gemini_key or not google_key:
#         st.error("⚠️ Please enter API Keys in the Sidebar or Home Page.")
#         st.stop()
        
#     with st.status("🕵️ Agent Working...", expanded=True) as status:
        
#         # --- STEP 1: READ OUR CONTENT FIRST ---
#         status.write(f"1️⃣ Learning Turacoz Context from: {my_ref_url}...")
#         my_content = analyze_page_assets(my_ref_url)
#         if not my_content or my_content['Word Count'] < 100:
#             st.error("⚠️ Could not read the Turacoz URL. Is it correct?")
#             st.stop()
            
#         our_expertise = my_content['title_tag']
#         status.write(f"✅ Understood Our Angle: '{our_expertise}'")

#         # --- STEP 2: FIND COMPETITOR BACKLINKS ---
#         status.write(f"2️⃣ Mining sites referencing **{comp_domain}**...")
        
#         # Strict Search: "Competitor" + "Keyword" - "CompetitorSite"
#         query = (
#             f'"{comp_domain}" "{keyword}" '
#             f'-site:{comp_domain} '
#             '-site:linkedin.com -site:facebook.com -site:twitter.com'
#         )
        
#         raw_results = search_google_official(query, google_key, google_cx)
        
#         if not raw_results:
#             status.update(label="No Data Found", state="error")
#             st.error("No third-party sites found linking to this competitor.")
#             st.stop()
        
#         status.write(f"✅ Found {len(raw_results)} potential targets. Analyzing relevance...")
        
#         # --- STEP 3: QUALIFY TARGETS ---
#         valid_targets = []
        
#         # Analyze top 10 results
#         for item in raw_results[:10]: 
#             status.write(f"   • Checking fit: {item['title'][:40]}...")
#             content = analyze_page_assets(item['url'])
            
#             # Filter: Must be real content (>300 words)
#             if content and content['Word Count'] > 300:
#                 item['full_text'] = content['clean_text']
#                 valid_targets.append(item)
        
#         if not valid_targets:
#             status.update(label="No Quality Targets Found", state="error")
#             st.warning("Found mentions, but they were low quality/spam.")
#             st.stop()

#         status.update(label=f"Analysis Complete: {len(valid_targets)} Targets Qualified", state="complete")
        
#     # --- STEP 4: GENERATE EMAILS (CONTEXTUAL) ---
#     st.subheader(f"📧 Generated Smart Pitches ({len(valid_targets)})")
    
#     genai.configure(api_key=gemini_key)
#     model = genai.GenerativeModel('gemini-2.5-flash')
    
#     progress = st.progress(0)
    
#     for i, target in enumerate(valid_targets):
#         with st.expander(f"Pitch #{i+1}: {target['title']}", expanded=True):
#             st.write(f"**Target Site:** {target['url']}")
#             st.caption(f"**Strategy:** Leverages our article *'{our_expertise}'* to prove authority.")
            
#             # --- THE "TURACOZ-FIRST" PROMPT ---
#             prompt = f"""
#             ACT AS: Sarayu, Senior SEO Lead at Turacoz.
#             TASK: Write a "Contextual Guest Post Pitch".
            
#             THE SCENARIO:
#             1. TARGET: They wrote an article "{target['title']}" ({target['url']}).
#             2. THEIR LINK: They linked to our competitor "{comp_domain}".
#             3. OUR EXPERTISE: We (Turacoz) have a specific article: "{our_expertise}" ({my_ref_url}).
            
#             EMAIL GOAL:
#             - Compliment their article (be specific).
#             - Mention we have deep expertise in this EXACT topic (referencing our article title).
#             - Propose a *Guest Post* that adds a new "Scientific/Medical" angle they are missing.
#             - DO NOT ask to replace the competitor link (that's rude). Ask to Contribute NEW value.
            
#             TONE: Professional, Medical/Scientific Authority, Collaborative.
#             """
            
#             try:
#                 email_draft = model.generate_content(prompt).text
#                 st.markdown(f'<div style="background-color:#f0fdf4; padding:20px; border-radius:10px; border:1px solid #bbf7d0;">{email_draft}</div>', unsafe_allow_html=True)
#             except Exception as e:
#                 st.error(f"AI Error: {str(e)}")
        
#         progress.progress((i + 1) / len(valid_targets))
        
#         if i < len(valid_targets) - 1:
#             time.sleep(3) 
                
#     st.success("✅ Context-Aware Campaign Generated!")















# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import time
# import os
# import random

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# st.set_page_config(page_title="Off-Page Outreach", page_icon="📧", layout="wide")

# st.title("🛡️ Phase 2: Context-Aware Outreach Agent")
# st.markdown("### 🎯 Competitor Backlink Intelligence & Guest Post Automation")

# # ------------------------------------------------------------------
# # 1. ROBUST HELPER FUNCTIONS
# # ------------------------------------------------------------------

# def get_stealth_headers():
#     """Rotates User-Agents to bypass bot detection."""
#     user_agents = [
#         "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
#         "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
#     ]
#     return {"User-Agent": random.choice(user_agents), "Referer": "https://www.google.com/"}

# def search_google_robust(keyword, comp_domain, api_key, cx_id):
#     """Try strict search first, then broaden to find mentions."""
#     results = []
    
#     # Strategy A: Brand Mention on Third Party Sites
#     # This is more successful than the 'link:' operator
#     query = f'"{comp_domain}" "{keyword}" -site:{comp_domain} -site:linkedin.com -site:twitter.com'
    
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         params = {'key': api_key, 'cx': cx_id, 'q': query, 'num': 10, 'gl': 'in'}
#         data = requests.get(url, params=params).json()
        
#         if 'items' in data:
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "glassdoor.co.in", "facebook.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if any(bad in link for bad in ignored): continue
#                 results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#     except:
#         pass
#     return results

# def analyze_page_assets_stealth(url):
#     """Scraper with Stealth Headers to prevent 'Could not read' errors."""
#     data = {"clean_text": "", "title_tag": "", "Word Count": 0}
#     try:
#         # 1. Try Trafilatura with stealth fetch
#         downloaded = trafilatura.fetch_url(url)
#         if downloaded:
#             text = trafilatura.extract(downloaded)
#             if text:
#                 data['clean_text'] = text
#                 data['Word Count'] = len(text.split())
        
#         # 2. Get Title via BeautifulSoup
#         response = requests.get(url, headers=get_stealth_headers(), timeout=10, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
#         title = soup.find('title')
#         data['title_tag'] = title.string.strip() if title else "Scientific Content"
#     except:
#         pass
#     return data

# # ------------------------------------------------------------------
# # 2. SIDEBAR
# # ------------------------------------------------------------------
# with st.sidebar:
#     st.header("⚙️ Settings")
#     gemini_key = st.text_input("Gemini API Key", type="password")
#     google_key = st.text_input("Google API Key", type="password")
#     google_cx = st.text_input("Search Engine ID (CX)")

# # ------------------------------------------------------------------
# # 3. APP INTERFACE
# # ------------------------------------------------------------------
# c1, c2 = st.columns(2)
# with c1:
#     keyword = st.text_input("Context Keyword", "Medical Writing")
#     my_ref_url = st.text_input("Our Reference URL (Context)", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2:
#     comp_domain = st.text_input("Competitor Domain", "propharmagroup.com")

# if st.button("🚀 Analyze & Generate Pitches", type="primary"):
#     if not gemini_key or not google_key:
#         st.error("⚠️ Please enter API Keys in the Sidebar.")
#         st.stop()

#     with st.status("🕵️ Agent Mining Outreach Leads...", expanded=True) as status:
        
#         # STEP 1: READ OUR CONTENT
#         status.write(f"1️⃣ Analyzing Turacoz Content for Pitch Context...")
#         my_content = analyze_page_assets_stealth(my_ref_url)
#         if my_content['Word Count'] < 50:
#             st.warning("⚠️ Scraper was blocked by your site. Using default context.")
#             our_expertise = "Medical Writing and Scientific Communications"
#         else:
#             our_expertise = my_content['title_tag']
        
#         # STEP 2: FIND COMPETITOR MENTIONS
#         status.write(f"2️⃣ Mining sites referencing **{comp_domain}** regarding **{keyword}**...")
#         raw_results = search_google_robust(keyword, comp_domain, google_key, google_cx)
        
#         if not raw_results:
#             status.update(label="❌ No Mentions Found", state="error")
#             st.error("Google found no third-party sites discussing this competitor and topic. Try a broader keyword (e.g., 'Pharma' or 'Life Sciences').")
#             st.stop()

#         # STEP 3: QUALIFY TARGETS
#         status.write(f"✅ Found {len(raw_results)} potential targets. Qualifying quality...")
#         valid_targets = []
#         for item in raw_results[:5]: # Qualify top 5 to save time
#             status.write(f" 🔍 Inspecting: {item['title'][:40]}...")
#             content = analyze_page_assets_stealth(item['url'])
            
#             if content['Word Count'] > 250:
#                 item['full_text'] = content['clean_text']
#                 valid_targets.append(item)
        
#         if not valid_targets:
#             status.update(label="⚠️ Low Quality Leads", state="error")
#             st.warning("Mentions found, but pages were too short or blocked. Using snippets for pitches.")
#             valid_targets = raw_results[:3] # Fallback to search snippets

#         status.update(label=f"🎯 {len(valid_targets)} High-Quality Targets Ready", state="complete")

#     # STEP 4: GENERATE EMAILS
#     st.subheader(f"📧 Outreach Pitches by Sarayu (Senior SEO Lead)")
#     genai.configure(api_key=gemini_key)
#     model = genai.GenerativeModel('gemini-2.5-flash')

    

#     for i, target in enumerate(valid_targets):
#         with st.expander(f"Pitch #{i+1}: {target['title']}", expanded=True):
#             st.write(f"🔗 **Target:** {target['url']}")
            
#             prompt = f"""
#             ACT AS: Sarayu, Senior SEO Lead at Turacoz.
#             TASK: Write a "Contextual Guest Post Pitch" to the editor of the site below.
            
#             SCENARIO:
#             - Their Article: "{target['title']}"
#             - Mentions Competitor: "{comp_domain}"
#             - Our Expertise: "{our_expertise}"
#             - Our Evidence: {my_ref_url}
            
#             EMAIL REQUIREMENTS:
#             1. Compliment a specific point from their title: "{target['title']}".
#             2. Pivot to Turacoz's scientific depth.
#             3. Propose a NEW topic that adds a "Medical Writing" angle they haven't covered.
#             4. TONE: Scientific, Authoritative, but Friendly.
#             5. Signature: Sarayu, Senior SEO Lead, Turacoz.
#             """
            
#             try:
#                 email = model.generate_content(prompt).text
#                 st.markdown(f'<div style="background-color:#f0fdf4; padding:20px; border-radius:10px; border:1px solid #bbf7d0; font-family:monospace;">{email}</div>', unsafe_allow_html=True)
#             except:
#                 st.error("AI Error generating pitch.")

#     st.success("✅ Outreach Campaign Ready!")





# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import time

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 🛠️ HELPER FUNCTIONS (ORIGINAL LOGIC)
# # ==============================================================================

# def search_google_official(keyword, api_key, cx_id):
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         params = {'key': api_key, 'cx': cx_id, 'q': keyword, 'num': 10, 'gl': 'in'}
#         data = requests.get(url, params=params).json()
#         results = []
#         if 'items' in data:
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "linkedin.com", "glassdoor.co.in", "facebook.com", "twitter.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if not any(bad in link for bad in ignored):
#                     results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#         return results
#     except: return []

# def analyze_page_assets(url, keyword=""):
#     data = {"clean_text": "", "title_tag": "", "Word Count": 0}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=10, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text if text else ""
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
#     except: pass
#     return data

# # ==============================================================================
# # 🖥️ UI (OFF-PAGE OUTREACH)
# # ==============================================================================
# st.title("🛡️ Phase 2: Context-Aware Outreach Agent")
# st.markdown("### 🎯 Competitor Backlink Intelligence & Guest Post Automation")

# gemini_key = st.session_state.get("GEMINI_API_KEY", "")
# google_key = st.session_state.get("GOOGLE_API_KEY", "")
# google_cx = st.session_state.get("GOOGLE_CX_ID", "")

# c1, c2 = st.columns(2)
# with c1:
#     keyword = st.text_input("Context Keyword", "Medical Writing")
#     my_ref_url = st.text_input("Our Reference URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2:
#     comp_domain = st.text_input("Competitor Domain", "propharmagroup.com")

# if st.button("🚀 Analyze Backlinks & Generate Pitches", type="primary"):
#     if not gemini_key:
#         st.error("⚠️ Missing Gemini API Key from Home page.")
#     else:
#         with st.status("🕵️ Agent Working...", expanded=True) as status:
#             my_content = analyze_page_assets(my_ref_url)
#             our_expertise = my_content['title_tag']
#             query = f'"{comp_domain}" "{keyword}" -site:{comp_domain} -site:linkedin.com -site:facebook.com'
#             raw_results = search_google_official(query, google_key, google_cx)
#             valid_targets = []
#             for item in raw_results[:10]:
#                 content = analyze_page_assets(item['url'])
#                 if content and content['Word Count'] > 300:
#                     item['full_text'] = content['clean_text']
#                     valid_targets.append(item)
#             status.update(label=f"Analysis Complete: {len(valid_targets)} Targets Qualified", state="complete")

#         genai.configure(api_key=gemini_key)
#         model = genai.GenerativeModel('gemini-2.5-flash')
#         for i, target in enumerate(valid_targets):
#             with st.expander(f"Pitch #{i+1}: {target['title']}", expanded=True):
#                 prompt = f"ACT AS: Sarayu, Senior SEO Lead at Turacoz. Write a Guest Post Pitch complimenting {target['title']} and offering a scientific angle based on {our_expertise}."
#                 email_draft = model.generate_content(prompt).text
#                 st.markdown(f'<div class="email-box">{email_draft}</div>', unsafe_allow_html=True)
#                 time.sleep(3)





# import streamlit as st
# import google.generativeai as genai
# from groq import Groq
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 🛠️ HELPER: 2026 GOOGLE SEARCH (With Error Debugging)
# # ==============================================================================
# def search_google_official(keyword, api_key, cx_id):
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         # 2026 Optimization: Added 'safe': 'off' and 'filter': '1'
#         params = {
#             'key': api_key, 
#             'cx': cx_id, 
#             'q': keyword, 
#             'num': 10, 
#             'gl': 'in',
#             'safe': 'off'
#         }
#         response = requests.get(url, params=params)
#         data = response.json()
        
#         # DEBUG: Catch specific Google 2026 Policy Errors
#         if "error" in data:
#             error_msg = data['error'].get('message', 'Unknown API Error')
#             st.error(f"⚠️ Google API Error: {error_msg}")
#             if "not enabled" in error_msg.lower():
#                 st.info("💡 Fix: Go to Cloud Console and ENABLE 'Custom Search API'.")
#             return []

#         results = []
#         if 'items' in data:
#             # High-priority medical writing filters
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", 
#                        "linkedin.com", "glassdoor.co.in", "facebook.com", "twitter.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if not any(bad in link for bad in ignored):
#                     results.append({
#                         'title': item.get('title'), 
#                         'url': link, 
#                         'desc': item.get('snippet', '')
#                     })
#         return results
#     except Exception as e:
#         st.error(f"System Error: {str(e)}")
#         return []

# def analyze_page_assets(url):
#     data = {"clean_text": "", "title_tag": "", "Word Count": 0, "SEO Score": 0}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=10, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text if text else ""
#         words = text.split()
#         data['Word Count'] = len(words)
#     except: pass
#     return data

# # ==============================================================================
# # 🖥️ UI: TURCOZ STRATEGIC AUDIT
# # ==============================================================================
# st.title("🛡️ Turacoz Strategic Intelligence")
# st.markdown("### 🎯 Head-to-Head Competitive & Outreach Agent")

# # Keys from Sidebar/Session
# gemini_key = st.session_state.get("GEMINI_API_KEY", "")
# google_key = st.session_state.get("GOOGLE_API_KEY", "")
# google_cx = st.session_state.get("GOOGLE_CX_ID", "")

# # Input Area
# c1, c2 = st.columns(2)
# with c1:
#     my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
#     keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
# with c2:
#     comp_domain = st.text_input("Competitor Domain (for Outreach)", "propharmagroup.com")

# if st.button("🚀 Run Full Strategic Audit", type="primary"):
#     if not gemini_key or not google_key:
#         st.error("⚠️ Keys missing! Check your sidebar.")
#     else:
#         with st.status("🕵️ Agent Working...", expanded=True) as status:
#             # 1. SEARCH FOR COMPETITORS
#             status.write("Searching Google Index...")
#             competitors = search_google_official(keyword, google_key, google_cx)
            
#             if not competitors:
#                 st.warning("❌ No results returned from Google.")
#                 st.stop()
            
#             # 2. PROCESS ON-PAGE DATA
#             status.write("Analyzing Top 3 Competitors...")
#             my_data = analyze_page_assets(my_url)
#             all_data = [my_data]
#             comp_blob = ""
            
#             for i, c in enumerate(competitors[:3]):
#                 c_data = analyze_page_assets(c['url'])
#                 comp_blob += f"COMPETITOR: {c['title']}\nTEXT: {c_data['clean_text'][:3000]}\n\n"
            
#             # 3. GENERATE STRATEGY WITH GEMINI
#             status.write("Drafting Action Plan...")
#             genai.configure(api_key=gemini_key)
#             model = genai.GenerativeModel('gemini-2.0-flash')
#             prompt = f"Write an SEO action plan to beat these competitors for '{keyword}'. My current title is '{my_data['title_tag']}'."
#             report = model.generate_content(prompt).text
            
#             status.update(label="Audit Complete!", state="complete")

#         st.subheader("📝 Strategic Action Plan")
#         st.markdown(f'<div style="background-color:#f0f2f6; padding:20px; border-radius:10px;">{report}</div>', unsafe_allow_html=True)







import streamlit as st
import google.generativeai as genai
import trafilatura
import requests
from bs4 import BeautifulSoup
import urllib3
import time

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ==============================================================================
# 🛠️ HELPER FUNCTIONS (WITH STEALTH HEADERS)
# ==============================================================================

def search_google_official(keyword, api_key, cx_id):
    """Google Search with Broad-Web parameters"""
    try:
        url = "https://www.googleapis.com/customsearch/v1"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/121.0.0.0'}
        params = {
            'key': api_key, 
            'cx': cx_id, 
            'q': keyword, 
            'num': 10, 
            'gl': 'in',
            'safe': 'off'
        }
        response = requests.get(url, params=params, headers=headers, timeout=10)
        data = response.json()
        
        if "error" in data:
            st.error(f"Google API Error: {data['error']['message']}")
            return []

        results = []
        if 'items' in data:
            ignored = ["wikipedia.org", "amazon.com", "youtube.com", "linkedin.com", "facebook.com"]
            for item in data['items']:
                link = item.get('link', '')
                if not any(bad in link for bad in ignored):
                    results.append({'title': item.get('title'), 'url': link})
        return results
    except Exception as e:
        return []

def analyze_page_assets(url):
    """Robust scraper for outreach context using Stealth Headers"""
    data = {"clean_text": "", "title_tag": "", "Word Count": 0}
    
    if not url: return data

    try:
        # Stealth headers to bypass Wordfence/Firewalls
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive"
        }
        
        # Try Trafilatura first
        downloaded = trafilatura.fetch_url(url)
        if downloaded:
            text = trafilatura.extract(downloaded)
            if text:
                data['clean_text'] = text[:2500]
                data['Word Count'] = len(text.split())
                data['title_tag'] = "Extracted Content"
                return data

        # Fallback to BeautifulSoup
        response = requests.get(url, headers=headers, timeout=10, verify=False)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            title = soup.find('title')
            data['title_tag'] = title.string.strip() if title else "Scientific Content"
            
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.extract()
            text = soup.get_text(separator=' ')
            text = " ".join(text.split())
            
            data['clean_text'] = text[:2500] if text else ""
            data['Word Count'] = len(text.split())
            
    except Exception as e:
        pass # Fail silently
        
    return data

# ==============================================================================
# 🖥️ UI (OFF-PAGE OUTREACH)
# ==============================================================================
st.set_page_config(page_title="Off-Page Outreach", page_icon="📧", layout="wide")

st.title("🛡️ Phase 2: Context-Aware Outreach Agent")
st.markdown("### 🎯 Competitor Backlink Intelligence & Guest Post Automation")

# Pull keys from Session State (or manual entry if running standalone)
if "GEMINI_API_KEY" in st.session_state:
    gemini_key = st.session_state["GEMINI_API_KEY"]
    google_key = st.session_state["GOOGLE_API_KEY"]
    google_cx = st.session_state["GOOGLE_CX_ID"]
else:
    st.sidebar.warning("⚠️ Running in Standalone Mode")
    gemini_key = st.sidebar.text_input("Gemini API Key", type="password")
    google_key = st.sidebar.text_input("Google API Key", type="password")
    google_cx = st.sidebar.text_input("Google CX ID")

c1, c2 = st.columns(2)
with c1:
    keyword = st.text_input("Context Keyword", "Medical Writing")
    my_ref_url = st.text_input("Our Reference URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
with c2:
    comp_domain = st.text_input("Competitor Domain", "propharmagroup.com")

if st.button("🚀 Analyze Backlinks & Generate Pitches", type="primary"):
    if not gemini_key or not google_key:
        st.error("⚠️ Missing API Keys. Please set them in the Sidebar or Home page.")
    else:
        with st.status("🕵️ Mining Outreach Leads...", expanded=True) as status:
            # STEP 1: LEARN OUR CONTEXT
            status.write("1️⃣ Learning Turacoz Expertise...")
            my_content = analyze_page_assets(my_ref_url)
            
            if my_content['Word Count'] > 50:
                our_expertise = my_content['title_tag'] if my_content['title_tag'] != "No Title Found" else "Expert Medical Writing"
                context_text = my_content['clean_text']
                status.write(f"✅ Read Turacoz Page: '{our_expertise}'")
            else:
                our_expertise = f"Expertise in {keyword}"
                context_text = f"We are a leading agency specializing in {keyword}."
                status.write(f"⚠️ URL Protected. Using Keyword Context: '{our_expertise}'")
            
            # STEP 2: FIND COMPETITOR MENTIONS
            status.write(f"2️⃣ Searching for sites mentioning {comp_domain}...")
            
            query = f'"{comp_domain}" "{keyword}" -site:{comp_domain}'
            raw_results = search_google_official(query, google_key, google_cx)
            
            if not raw_results:
                status.write("⚠️ Direct mentions restricted. Switching to 'Guest Post' search mode...")
                query = f'"{keyword}" guest post OR "write for us"'
                raw_results = search_google_official(query, google_key, google_cx)

            if not raw_results:
                st.error("❌ No targets found. Try a broader keyword.")
                st.stop()
            
            valid_targets = []
            for item in raw_results[:5]:
                status.write(f"Qualifying: {item['title'][:40]}...")
                content = analyze_page_assets(item['url'])
                if content and content['Word Count'] > 200:
                    item['full_text'] = content['clean_text']
                    valid_targets.append(item)
            
            status.update(label=f"Analysis Complete: {len(valid_targets)} Targets Ready", state="complete")

        # STEP 3: GENERATE PITCHES
        st.subheader(f"📧 Outreach Pitches ({len(valid_targets)})")
        
        try:
            # 🟢 HARDCODED TO GEMINI 2.0 FLASH
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-2.0-flash')
            
            for i, target in enumerate(valid_targets):
                with st.expander(f"Pitch #{i+1}: {target['title']}", expanded=True):
                    st.write(f"**Target Site:** {target['url']}")
                    st.caption(f"**Strategy:** Leverages '{our_expertise}' to prove authority.")
                    
                    prompt = f"""
                    ACT AS: Sarayu, Senior SEO Lead at Turacoz. 
                    TASK: Write a guest post pitch to the editor of: {target['url']}
                    
                    CONTEXT:
                    - They wrote about: {target['title']}
                    - Our Expertise: {our_expertise}
                    - Our Context: {context_text[:500]}
                    
                    EMAIL STRUCTURE:
                    1. Subject Line: Catchy and relevant.
                    2. Compliment their recent article.
                    3. Briefly mention Turacoz's scientific background in this field.
                    4. Propose 3 unique article ideas we could write for them.
                    
                    TONE: Professional, Medical, Collaborative.
                    """
                    
                    email_draft = model.generate_content(prompt).text
                    st.markdown(f'<div style="background-color:#f0fdf4; padding:20px; border-radius:8px; border:1px solid #bbf7d0; font-family:monospace; color:#166534; white-space:pre-wrap;">{email_draft}</div>', unsafe_allow_html=True)
                    
                    time.sleep(1) # Prevent hitting rate limits
                    
        except Exception as e:
            st.error(f"AI Generation Failed: {str(e)}")