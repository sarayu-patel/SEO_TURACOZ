# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time
# from google.generativeai.types import HarmCategory, HarmBlockThreshold

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 1. PAGE CONFIGURATION & STYLING
# # ==============================================================================
# st.set_page_config(
#     page_title="Turacoz Strategic Intelligence",
#     page_icon="🚀",
#     layout="wide",
#     initial_sidebar_state="collapsed"
# )

# st.markdown("""
# <style>
#     .stApp { background-color: #f8f9fa; }
#     h1 { color: #0f172a; font-family: 'Helvetica Neue', sans-serif; font-weight: 800; }
#     h3 { color: #334155; }
    
#     .strategy-box { 
#         background-color: #ffffff; 
#         padding: 25px; 
#         border-radius: 10px; 
#         border-left: 5px solid #2563eb; 
#         box-shadow: 0 4px 15px rgba(0,0,0,0.05);
#         margin-bottom: 20px;
#     }
    
#     .strategy-box table {
#         width: 100%;
#         border-collapse: collapse;
#         margin: 15px 0;
#     }
#     .strategy-box th {
#         background-color: #f1f5f9;
#         color: #1e293b;
#         font-weight: bold;
#         padding: 10px;
#         border: 1px solid #e2e8f0;
#     }
#     .strategy-box td {
#         padding: 10px;
#         border: 1px solid #e2e8f0;
#         color: #475569;
#     }
    
#     .comp-card {
#         background-color: white;
#         padding: 12px;
#         margin-bottom: 8px;
#         border: 1px solid #e2e8f0;
#         border-radius: 6px;
#         transition: transform 0.1s;
#     }
#     .comp-card:hover { transform: scale(1.01); border-color: #2563eb; }
#     a { text-decoration: none; color: #2563eb; font-weight: bold; }
    
#     .email-box {
#         background-color: #f0fdf4;
#         padding: 20px;
#         border: 1px solid #bbf7d0;
#         border-radius: 8px;
#         font-family: 'Courier New', monospace;
#         color: #166534;
#         white-space: pre-wrap;
#     }
# </style>
# """, unsafe_allow_html=True)

# # ==============================================================================
# # 2. SHARED HELPER FUNCTIONS
# # ==============================================================================

# def search_google_official(keyword, api_key, cx_id):
#     """Google Official Search (Restricted Mode Compatible)"""
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         # Standard Headers to avoid bot detection
#         headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/121.0.0.0'}
#         params = {
#             'key': api_key, 
#             'cx': cx_id, 
#             'q': keyword, 
#             'num': 10, 
#             'gl': 'in' 
#         }
#         response = requests.get(url, params=params, headers=headers, timeout=10)
#         data = response.json()
        
#         results = []
#         if 'items' in data:
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "linkedin.com", "facebook.com", "twitter.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if any(bad in link for bad in ignored): continue
#                 results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#         return results
#     except Exception:
#         return []

# def analyze_page_assets(url, keyword=""):
#     """Stealth Scraper with Token Optimization (Text Limit)"""
#     if not url: return None
    
#     data = {
#         "Name": "", "Role": "",
#         "SEO Score": 0, "GEO Score": 0,
#         "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0,
#         "clean_text": "", "title_tag": ""
#     }
    
#     try:
#         headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"}
#         response = requests.get(url, headers=headers, timeout=12, verify=False)
        
#         soup = BeautifulSoup(response.content, 'html.parser')
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
        
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
        
#         # 🟢 CRITICAL FIX from Feb 12: Limit text to 2000 chars to save tokens
#         data['clean_text'] = text[:2000] if text else ""
        
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
        
#         # Scoring Logic
#         if len(words) > 0:
#             seo_points = min(40, (len(words)/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4))
#             data['SEO Score'] = int(seo_points)
            
#             geo_points = min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3)) + min(20, (len(words)/1500*20))
#             data['GEO Score'] = int(geo_points)
#     except: pass
#     return data

# def generate_prescriptive_report(api_key, my_data, comp_blob, keyword, top_competitor_name):
#     """THE ON-PAGE AI AGENT"""
#     try:
#         genai.configure(api_key=api_key)
#         # Using Gemini 2.0 Flash as per Feb 12 update
#         model = genai.GenerativeModel('gemini-2.0-flash')
        
#         prompt = f"""
#         ACT AS: A Senior SEO Strategist writing a 'Crisis Report' for the CEO.
#         OBJECTIVE: We are losing to "{top_competitor_name}" for the keyword "{keyword}".
        
#         ---
#         DATA SOURCE 1: OUR WEBSITE (Turacoz)
#         - Title Tag: "{my_data['title_tag']}"
#         - Word Count: {my_data['Word Count']}
#         - Lists/Bullets: {my_data['List Count']}
#         - Content Start: {my_data['clean_text']}
        
#         ---
#         DATA SOURCE 2: TOP COMPETITORS
#         {comp_blob}
        
#         ---
        
#         TASK: Write a Sensitive, High-Impact Action Plan.
        
#         OUTPUT FORMAT (Strict Markdown):
        
#         ## 1. 🚨 The Verdict: Why is {top_competitor_name} Ranking #1?
#         * **The "Secret Sauce":** (Compare depth/quality in 2 sentences)
#         * **Trust Factors:** (What makes them look authoritative?)
        
#         ## 2. 📝 Exact Changes for Our Page
#         * **CHANGE H1 TAG:** Currently: "{my_data['title_tag']}" -> **CHANGE TO:** "[Write a Better Title]"
#         * **ADD THIS SECTION:** (Specific missing topic)
#         * **REMOVE/EDIT:** (What to cut)
        
#         ## 3. ⚔️ Keyword Battleground (The Gap)
#         *Create a Markdown Table comparing usage.*
        
#         | Missing Keyword | How Competitors Use It | Our Gap |
#         | :--- | :--- | :--- |
#         | **[Keyword 1]** | [e.g. "Used in H2 Headers"] | [e.g. "Not present"] |
#         | **[Keyword 2]** | [e.g. "In first paragraph"] | [e.g. "Not present"] |
        
#         ## 4. 🤖 GEO (AI) Visibility Check
#         * **Bullet Point Gap:** We have {my_data['List Count']} lists. Competitors rely on lists for AI. **Action:** Add a list of "Key Benefits" immediately.
#         """
        
#         response = model.generate_content(prompt)
#         return response.text if response.parts else "⚠️ AI Generation Failed."
#     except Exception as e: return f"Error: {str(e)}"

# # ==============================================================================
# # 3. SIDEBAR & NAVIGATION
# # ==============================================================================
# with st.sidebar:
#     st.header("⚙️ Settings")
#     app_mode = st.selectbox("Select Module", ["On-Page Audit (Phase 1)", "Off-Page Outreach (Phase 2)"])
#     st.divider()
    
#     gemini_key = st.text_input("Gemini API Key", type="password")
#     google_key = st.text_input("Google API Key", type="password")
#     google_cx = st.text_input("Search Engine ID (CX)")
#     st.info("System: 2026 Ready 🟢")

# # ==============================================================================
# # 4. MODULE A: ON-PAGE AUDIT (PHASE 1)
# # ==============================================================================
# if app_mode == "On-Page Audit (Phase 1)":
    
#     col_logo, col_title = st.columns([1, 5])
#     with col_title:
#         st.title("Turacoz Strategic Intelligence")
#         st.markdown("##### 🚀 Head-to-Head Competitive Audit")

#     st.divider()

#     c1, c2, c3 = st.columns([3, 3, 1])
#     with c1:
#         my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
#     with c2:
#         keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
#     with c3:
#         st.write("") 
#         st.write("") 
#         run_btn = st.button("🚀 Run Audit", type="primary")

#     if run_btn:
#         if not gemini_key or not google_key:
#             st.error("⚠️ Please enter API Keys in the Sidebar.")
#             st.stop()

#         with st.status("🕵️ Agent is Analyzing Market Data...", expanded=True) as status:
            
#             # 1. SEARCH
#             status.write("1️⃣ Identifying Market Leaders...")
#             competitors = search_google_official(keyword, google_key, google_cx)
#             final_comps = [c for c in competitors if my_url not in c['url']]
            
#             if not final_comps:
#                 status.update(label="No Competitors Found", state="error")
#                 st.stop()

#             # 2. ANALYZE
#             status.write("2️⃣ Extracting Intelligence (Stealth Scrape)...")
#             my_data = analyze_page_assets(my_url, keyword)
#             my_data['Role'] = "Turacoz (Us)"
#             my_data['Name'] = "Turacoz"
            
#             all_data = [my_data]
#             comp_blob = ""
            
#             for i, c in enumerate(final_comps[:3]):
#                 status.write(f"   • Scanning #{i+1}: {c['title']}...")
#                 c_data = analyze_page_assets(c['url'], keyword)
#                 if c_data:
#                     c_data['Role'] = "Competitor"
#                     c_data['Name'] = c['title'][:30]
#                     all_data.append(c_data)
#                     comp_blob += f"\nCOMPETITOR #{i+1} ({c['title']}):\n{c_data['clean_text']}\n"
            
#             # 3. REPORT
#             status.write("3️⃣ Generating Strategic Action Plan...")
#             top_competitor_name = final_comps[0]['title']
#             report = generate_prescriptive_report(gemini_key, my_data, comp_blob, keyword, top_competitor_name)
            
#             status.update(label="Analysis Complete", state="complete")

#         # OUTPUTS
#         st.subheader("📝 Strategic Action Plan")
#         st.markdown('<div class="strategy-box">', unsafe_allow_html=True)
#         st.markdown(report)
#         st.markdown('</div>', unsafe_allow_html=True)

#         st.subheader("📊 Comparative Scorecard")
#         df = pd.DataFrame(all_data)
#         st.dataframe(
#             df[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count", "List Count"]],
#             use_container_width=True
#         )

#         st.markdown("---")
#         st.subheader(f"🌍 Top 5 Competitors Ranking for '{keyword}'")
#         c_col1, c_col2 = st.columns(2)
#         for i, c in enumerate(final_comps[:5]):
#             with (c_col1 if i % 2 == 0 else c_col2):
#                 st.markdown(f"""
#                 <div class="comp-card">
#                     <span style='color:#64748b; font-size:0.8em; font-weight:bold;'>RANK #{i+1}</span><br>
#                     <a href="{c['url']}" target="_blank">{c['title']}</a><br>
#                     <span style='font-size:0.8em; color:#334155;'>{c['desc']}</span>
#                 </div>
#                 """, unsafe_allow_html=True)
#         st.download_button("📥 Download Report", report, file_name="Turacoz_Report.md")


# # ==============================================================================
# # 5. MODULE B: OFF-PAGE OUTREACH (PHASE 2 - CONTEXT AWARE)
# # ==============================================================================
# elif app_mode == "Off-Page Outreach (Phase 2)":
#     st.title("🛡️ Phase 2: Context-Aware Outreach Agent")
#     st.markdown("### 🎯 Competitor Backlink Intelligence & Guest Post Automation")
#     st.info("Strategy: Analyze competitor backlinks and leverage Turacoz content to win Guest Posts.")

#     c1, c2 = st.columns(2)
#     with c1:
#         keyword = st.text_input("Context Keyword", "Medical Writing")
#         my_ref_url = st.text_input("Our Reference URL (Turacoz Blog)", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
#     with c2:
#         comp_domain = st.text_input("Competitor Domain (e.g., propharmagroup.com)", "propharmagroup.com")
        
#     if st.button("🚀 Analyze Backlinks & Generate Pitches", type="primary"):
#         if not gemini_key:
#             st.error("⚠️ Missing Gemini API Key")
#             st.stop()
            
#         with st.status("🕵️ Agent Working...", expanded=True) as status:
            
#             # --- STEP 1: READ OUR CONTENT FIRST ---
#             status.write(f"1️⃣ Learning Turacoz Context from: {my_ref_url}...")
#             my_content = analyze_page_assets(my_ref_url)
#             if not my_content or my_content['Word Count'] < 100:
#                 st.error("⚠️ Could not read the Turacoz URL. Is it correct?")
#                 st.stop()
                
#             our_expertise = my_content['title_tag']
#             status.write(f"✅ Understood Our Angle: '{our_expertise}'")

#             # --- STEP 2: FIND COMPETITOR BACKLINKS ---
#             status.write(f"2️⃣ Mining sites referencing **{comp_domain}**...")
            
#             query = (
#                 f'"{comp_domain}" "{keyword}" '
#                 f'-site:{comp_domain} '
#                 f'-site:linkedin.com -site:facebook.com -site:twitter.com'
#             )
            
#             raw_results = search_google_official(query, google_key, google_cx)
            
#             if not raw_results:
#                 status.update(label="No Data Found", state="error")
#                 st.error("No third-party sites found linking to this competitor.")
#                 st.stop()
            
#             status.write(f"✅ Found {len(raw_results)} potential targets. Analyzing relevance...")
            
#             # --- STEP 3: QUALIFY TARGETS ---
#             valid_targets = []
#             for item in raw_results[:10]: 
#                 status.write(f"   • Checking fit: {item['title'][:40]}...")
#                 content = analyze_page_assets(item['url'])
                
#                 if content and content['Word Count'] > 300:
#                     item['full_text'] = content['clean_text']
#                     valid_targets.append(item)
            
#             if not valid_targets:
#                 status.update(label="No Quality Targets Found", state="error")
#                 st.warning("Found mentions, but they were low quality/spam.")
#                 st.stop()

#             status.update(label=f"Analysis Complete: {len(valid_targets)} Targets Qualified", state="complete")
            
#         # --- STEP 4: GENERATE EMAILS (CONTEXTUAL) ---
#         st.subheader(f"📧 Generated Smart Pitches ({len(valid_targets)})")
        
#         genai.configure(api_key=gemini_key)
#         model = genai.GenerativeModel('gemini-2.0-flash')
        
#         progress = st.progress(0)
        
#         for i, target in enumerate(valid_targets):
#             with st.expander(f"Pitch #{i+1}: {target['title']}", expanded=True):
#                 st.write(f"**Target Site:** {target['url']}")
#                 st.caption(f"**Strategy:** Leverages our article *'{our_expertise}'* to prove authority.")
                
#                 # --- THE "TURACOZ-FIRST" PROMPT (SARAYU) ---
#                 prompt = f"""
#                 ACT AS: Sarayu, Senior SEO Lead at Turacoz.
#                 TASK: Write a "Contextual Guest Post Pitch".
                
#                 THE SCENARIO:
#                 1. TARGET: They wrote an article "{target['title']}" ({target['url']}).
#                 2. THEIR LINK: They linked to our competitor "{comp_domain}".
#                 3. OUR EXPERTISE: We (Turacoz) have a specific article: "{our_expertise}" ({my_ref_url}).
                
#                 EMAIL GOAL:
#                 - Compliment their article (be specific).
#                 - Mention we have deep expertise in this EXACT topic (referencing our article title).
#                 - Propose a *Guest Post* that adds a new "Scientific/Medical" angle they are missing.
#                 - DO NOT ask to replace the competitor link (that's rude). Ask to Contribute NEW value.
                
#                 TONE: Professional, Medical/Scientific Authority, Collaborative.
#                 """
                
#                 try:
#                     email_draft = model.generate_content(prompt).text
#                     st.markdown(f'<div class="email-box">{email_draft}</div>', unsafe_allow_html=True)
#                 except Exception as e:
#                     st.error(f"AI Error: {str(e)}")
            
#             progress.progress((i + 1) / len(valid_targets))
            
#             if i < len(valid_targets) - 1:
#                 time.sleep(2) 
                    
#         st.success("✅ Context-Aware Campaign Generated!")





# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time
# import json

# # Disable SSL warnings for scraper stability
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 1. PAGE CONFIGURATION & STYLING
# # ==============================================================================
# st.set_page_config(
#     page_title="Turacoz Strategic Intelligence",
#     page_icon="🚀",
#     layout="wide",
#     initial_sidebar_state="collapsed"
# )

# st.markdown("""
# <style>
#     .stApp { background-color: #f8f9fa; }
#     h1 { color: #0f172a; font-family: 'Helvetica Neue', sans-serif; font-weight: 800; }
#     h3 { color: #334155; }
    
#     .strategy-box { 
#         background-color: #ffffff; 
#         padding: 25px; 
#         border-radius: 10px; 
#         border-left: 5px solid #2563eb; 
#         box-shadow: 0 4px 15px rgba(0,0,0,0.05);
#         margin-bottom: 20px;
#     }
    
#     .comp-card {
#         background-color: white;
#         padding: 12px;
#         margin-bottom: 8px;
#         border: 1px solid #e2e8f0;
#         border-radius: 6px;
#         transition: transform 0.1s;
#     }
#     .comp-card:hover { transform: scale(1.01); border-color: #2563eb; }
    
#     .email-box {
#         background-color: #f0fdf4;
#         padding: 20px;
#         border: 1px solid #bbf7d0;
#         border-radius: 8px;
#         font-family: 'Courier New', monospace;
#         color: #166534;
#         white-space: pre-wrap;
#     }
# </style>
# """, unsafe_allow_html=True)

# # ==============================================================================
# # 2. CORE UTILITY FUNCTIONS (SERPER & SCRAPER)
# # ==============================================================================

# def search_entire_web_serper(keyword, serper_api_key):
#     """
#     Uses Serper.dev to bypass Google's 'Search Entire Web' restrictions.
#     Returns real-time organic search results.
#     """
#     url = "https://google.serper.dev/search"
#     payload = json.dumps({
#         "q": keyword,
#         "gl": "in",  # Results tailored for India
#         "num": 10
#     })
#     headers = {
#         'X-API-KEY': serper_api_key,
#         'Content-Type': 'application/json'
#     }
    
#     try:
#         response = requests.post(url, headers=headers, data=payload, timeout=10)
#         data = response.json()
        
#         results = []
#         if 'organic' in data:
#             # Filter out non-strategic sites
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "facebook.com", "linkedin.com"]
#             for item in data['organic']:
#                 link = item.get('link', '')
#                 if any(bad in link for bad in ignored): continue
#                 results.append({
#                     'title': item.get('title'),
#                     'url': link,
#                     'desc': item.get('snippet', '')
#                 })
#         return results
#     except Exception as e:
#         st.error(f"Search API Error: {str(e)}")
#         return []

# def analyze_page_assets(url):
#     """Stealth Scraper with Word Count and Asset Analysis"""
#     if not url: return None
    
#     data = {
#         "Name": "", "Role": "", "SEO Score": 0, "GEO Score": 0,
#         "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0,
#         "clean_text": "", "title_tag": ""
#     }
    
#     try:
#         headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/121.0.0.0"}
#         response = requests.get(url, headers=headers, timeout=12, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
        
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2', 'h3']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
        
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text[:2000] if text else ""
        
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
        
#         # Scoring Logic (SEO and Generative Engine Optimization)
#         if len(words) > 0:
#             data['SEO Score'] = int(min(100, (len(words)/1500 * 50) + (data['H2 Count']*5)))
#             data['GEO Score'] = int(min(100, (data['List Count']*10) + (data['H2 Count']*5)))
#     except: pass
#     return data

# def generate_prescriptive_report(gemini_key, my_data, comp_blob, keyword, top_comp_name):
#     """AI Strategy Agent using Gemini 2.0 Flash"""
#     try:
#         genai.configure(api_key=gemini_key)
#         model = genai.GenerativeModel('gemini-2.0-flash')
        
#         prompt = f"""
#         ACT AS: A Senior SEO Strategist writing for the Turacoz Leadership Team.
#         CONTEXT: We are being outranked by "{top_comp_name}" for the keyword "{keyword}".
        
#         OUR PAGE DATA:
#         - Title: {my_data['title_tag']}
#         - Word Count: {my_data['Word Count']}
#         - Bullet Points: {my_data['List Count']}
#         - Content Excerpt: {my_data['clean_text']}
        
#         COMPETITOR INTELLIGENCE:
#         {comp_blob}
        
#         TASK: Generate a high-impact Markdown report covering:
#         1. THE VERDICT: Why we are losing (content depth vs authority).
#         2. PAGE OPTIMIZATION: Specific changes to H1/Title and missing semantic topics.
#         3. KEYWORD GAP: A table comparing keyword presence.
#         4. AI (GEO) READINESS: How to improve list/structured data for AI visibility.
#         """
#         response = model.generate_content(prompt)
#         return response.text
#     except Exception as e:
#         return f"AI Generation Error: {str(e)}"

# # ==============================================================================
# # 3. SIDEBAR NAVIGATION
# # ==============================================================================
# with st.sidebar:
#     st.header("⚙️ Configuration")
#     app_mode = st.selectbox("Select Module", ["On-Page Audit (Phase 1)", "Off-Page Outreach (Phase 2)"])
#     st.divider()
    
#     gemini_key = st.text_input("Gemini API Key", type="password")
#     serper_key = st.text_input("Serper API Key", type="password", help="Get from serper.dev")
#     st.info("System: 2026 Web Search Active 🟢")

# # ==============================================================================
# # 4. MODULE A: ON-PAGE AUDIT (PHASE 1)
# # ==============================================================================
# if app_mode == "On-Page Audit (Phase 1)":
#     st.title("Turacoz Strategic Intelligence")
#     st.markdown("##### 🚀 Head-to-Head Competitive Audit")
#     st.divider()

#     c1, c2, c3 = st.columns([3, 3, 1])
#     with c1:
#         my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
#     with c2:
#         keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
#     with c3:
#         st.write("") 
#         st.write("") 
#         run_btn = st.button("🚀 Run Audit", type="primary")

#     if run_btn:
#         if not gemini_key or not serper_key:
#             st.error("⚠️ API Keys Missing!")
#             st.stop()

#         with st.status("🕵️ Agent Scoping Market Competition...", expanded=True) as status:
#             # 1. SEARCH
#             status.write("1️⃣ Identifying ranking leaders via Serper...")
#             competitors = search_entire_web_serper(keyword, serper_key)
#             final_comps = [c for c in competitors if my_url not in c['url']]
            
#             if not final_comps:
#                 status.update(label="No Data Found", state="error")
#                 st.stop()

#             # 2. ANALYZE
#             status.write("2️⃣ Extracting Asset Intelligence...")
#             my_data = analyze_page_assets(my_url)
#             my_data.update({"Role": "Turacoz (Us)", "Name": "Turacoz"})
            
#             all_data = [my_data]
#             comp_blob = ""
#             for i, c in enumerate(final_comps[:3]):
#                 status.write(f"   • Analyzing competitor #{i+1}: {c['title'][:30]}...")
#                 c_data = analyze_page_assets(c['url'])
#                 if c_data:
#                     c_data.update({"Role": "Competitor", "Name": c['title'][:25]})
#                     all_data.append(c_data)
#                     comp_blob += f"\nCOMPETITOR #{i+1} ({c['title']}):\n{c_data['clean_text']}\n"
            
#             # 3. REPORT
#             status.write("3️⃣ Gemini building Action Plan...")
#             report = generate_prescriptive_report(gemini_key, my_data, comp_blob, keyword, final_comps[0]['title'])
#             status.update(label="Analysis Complete!", state="complete")

#         st.subheader("📝 Strategic Action Plan")
#         st.markdown(f'<div class="strategy-box">{report}</div>', unsafe_allow_html=True)

#         st.subheader("📊 Comparative Scorecard")
#         st.dataframe(pd.DataFrame(all_data)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count"]], use_container_width=True)

# # ==============================================================================
# # 5. MODULE B: OFF-PAGE OUTREACH (PHASE 2)
# # ==============================================================================
# elif app_mode == "Off-Page Outreach (Phase 2)":
#     st.title("🛡️ Phase 2: Context-Aware Outreach")
    
#     c1, c2 = st.columns(2)
#     with c1:
#         keyword = st.text_input("Target Keyword", "Medical Writing")
#         my_ref_url = st.text_input("Turacoz Article Link", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
#     with c2:
#         comp_domain = st.text_input("Competitor Domain", "propharmagroup.com")

#     if st.button("🚀 Find Opportunities", type="primary"):
#         with st.status("🕵️ Searching for Mentions...") as status:
#             query = f'"{comp_domain}" {keyword} -site:{comp_domain}'
#             targets = search_entire_web_serper(query, serper_key)
            
#             st.subheader(f"📧 Intelligent Pitches ({len(targets[:5])})")
#             for i, t in enumerate(targets[:5]):
#                 with st.expander(f"Pitch Strategy for: {t['title']}"):
#                     st.write(f"**Target URL:** {t['url']}")
                    
#                     genai.configure(api_key=gemini_key)
#                     model = genai.GenerativeModel('gemini-2.0-flash')
#                     pitch = model.generate_content(f"Write a highly professional guest post pitch to the author of {t['url']}. Mention they linked to {comp_domain}. Explain that Turacoz provides a more updated scientific perspective in our article at {my_ref_url}. Be polite, not aggressive.").text
#                     st.markdown(f'<div class="email-box">{pitch}</div>', unsafe_allow_html=True)
#             status.update(label="Success!", state="complete")







# import streamlit as st
# import google.generativeai as genai
# from openai import OpenAI
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 1. DYNAMIC MULTI-MODE SEARCH HANDSHAKE
# # ==============================================================================

# def fetch_search_results(query, search_mode, api_key, cx_id=None):
#     """Switch between Google CSE (Static/Semi-Dynamic) and Serper (Fully Dynamic)"""
#     results = []
#     try:
#         if search_mode == "Serper.ai (Fully Dynamic)":
#             url = "https://google.serper.dev/search"
#             headers = {'X-API-KEY': api_key, 'Content-Type': 'application/json'}
#             response = requests.post(url, headers=headers, json={"q": query, "gl": "in"}, timeout=10)
#             data = response.json()
#             if 'organic' in data:
#                 for item in data['organic']:
#                     results.append({'title': item['title'], 'url': item['link'], 'desc': item.get('snippet', '')})
        
#         else: # Google Custom Search
#             url = "https://www.googleapis.com/customsearch/v1"
#             params = {'key': api_key, 'cx': cx_id, 'q': query, 'num': 10, 'gl': 'in', 'safe': 'off'}
#             response = requests.get(url, params=params, timeout=10)
#             data = response.json()
#             if 'items' in data:
#                 for item in data['items']:
#                     results.append({'title': item['title'], 'url': item['link'], 'desc': item.get('snippet', '')})
        
#         # Filter junk
#         ignored = ["wikipedia.org", "amazon.com", "youtube.com", "linkedin.com"]
#         return [r for r in results if not any(bad in r['url'] for bad in ignored)]
#     except Exception as e:
#         st.error(f"Search Error ({search_mode}): {e}")
#         return []

# # ==============================================================================
# # 2. THE STEALTH SCRAPER (TOKEN OPTIMIZED)
# # ==============================================================================

# def analyze_page_assets(url):
#     if not url: return None
#     data = {"SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0, "clean_text": "", "title_tag": ""}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=10, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
        
#         # 🟢 THE SQUEEZE: Essential to avoid Quota Crashes across all APIs
#         data['clean_text'] = text[:2000] if text else ""
#         data['Word Count'] = len(text.split()) if text else 0
#         data['title_tag'] = soup.find('title').string if soup.find('title') else "No Title"
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
#     except: pass
#     return data

# # ==============================================================================
# # 3. MULTI-MODEL AI AGENT (GEMINI vs OPENAI)
# # ==============================================================================

# def generate_ai_report(model_choice, api_key, prompt):
#     """Bridges different AI providers based on user choice"""
#     try:
#         if model_choice == "Gemini 1.5 Flash":
#             genai.configure(api_key=api_key)
#             model = genai.GenerativeModel('gemini-1.5-flash')
#             return model.generate_content(prompt).text
        
#         elif model_choice == "OpenAI GPT-4o":
#             client = OpenAI(api_key=api_key)
#             response = client.chat.completions.create(
#                 model="gpt-4o",
#                 messages=[{"role": "user", "content": prompt}]
#             )
#             return response.choices[0].message.content
#     except Exception as e:
#         return f"AI Error: {str(e)}"

# # ==============================================================================
# # 4. SIDEBAR - MULTI-USER CONFIGURATION
# # ==============================================================================

# with st.sidebar:
#     st.header("👤 User Configuration")
#     ai_provider = st.selectbox("AI Model Provider", ["Gemini 1.5 Flash", "OpenAI GPT-4o"])
#     ai_key = st.text_input(f"{ai_provider} API Key", type="password")
    
#     st.divider()
    
#     search_provider = st.selectbox("Search Engine", ["Serper.ai (Fully Dynamic)", "Google CSE (Legacy)"])
#     search_key = st.text_input(f"{search_provider} API Key", type="password")
    
#     cx_id = ""
#     if search_provider == "Google CSE (Legacy)":
#         cx_id = st.text_input("Search Engine ID (CX)")
    
#     st.success(f"Mode: {ai_provider} + {search_provider}")

# # ==============================================================================
# # 5. CORE EXECUTION LOGIC
# # ==============================================================================

# st.title("🚀 Turacoz Strategic Intelligence")
# st.markdown("### Multi-Mode Competitive Audit Dashboard")

# c1, c2 = st.columns(2)
# with c1:
#     my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2:
#     keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")

# if st.button("🚀 Execute Strategic Analysis", type="primary"):
#     if not ai_key or not search_key:
#         st.error("🚨 Missing API Keys in Sidebar!")
#     else:
#         with st.status("🕵️ Running Multi-Mode Agent...", expanded=True) as status:
            
#             # --- PHASE 1: SEARCH ---
#             status.write(f"1️⃣ Using {search_provider} to find competitors...")
#             comps = fetch_search_results(keyword, search_provider, search_key, cx_id)
            
#             if not comps:
#                 st.error("No competitors found. Check Search Key/CX ID.")
#                 st.stop()

#             # --- PHASE 2: SCRAPE ---
#             status.write("2️⃣ Extracting competitor intelligence...")
#             my_data = analyze_page_assets(my_url)
#             comp_blob = ""
#             for res in comps[:2]:
#                 status.write(f"   • Scraping: {res['title']}...")
#                 c_data = analyze_page_assets(res['url'])
#                 if c_data:
#                     comp_blob += f"\nCOMPETITOR: {res['title']}\nCONTENT: {c_data['clean_text']}\n"

#             # --- PHASE 3: AI GENERATION ---
#             status.write(f"3️⃣ Consulting {ai_provider} for Strategy...")
            
#             main_prompt = f"""
#             Act as Sarayu, Senior SEO Lead. Compare {my_url} against competitors for '{keyword}'.
#             OUR DATA: {my_data['title_tag']} | {my_data['clean_text'][:1000]}
#             COMPETITORS: {comp_blob[:2000]}
#             Provide a Verdict, Action Plan, and Keyword Gap Table.
#             """
            
#             report = generate_ai_report(ai_provider, ai_key, main_prompt)
#             st.markdown(report)
            
#             # Cooldown
#             time.sleep(5)
            
#             social_prompt = f"Convert this SEO audit into a viral LinkedIn post. Content: {report[:1000]}"
#             social_post = generate_ai_report(ai_provider, ai_key, social_prompt)
            
#             st.subheader("🟦 LinkedIn Post Draft")
#             st.code(social_post)
            
#             status.update(label="Analysis Complete!", state="complete")




# import streamlit as st
# import google.generativeai as genai
# from serpapi import GoogleSearch  # pip install google-search-results
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time
# import datetime

# # Disable SSL warnings for scientific/medical site scraping
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 1. PAGE CONFIGURATION & CUSTOM TURACOZ STYLING
# # ==============================================================================
# st.set_page_config(
#     page_title="Turacoz Strategic Intelligence",
#     page_icon="🛡️",
#     layout="wide"
# )

# st.markdown("""
# <style>
#     .stApp { background-color: #fcfcfc; }
#     .main-title { color: #1e3a8a; font-weight: 800; font-size: 38px; margin-bottom: 10px; }
#     .strategy-box { 
#         background-color: #ffffff; padding: 25px; border-radius: 12px; 
#         border-left: 8px solid #1e3a8a; box-shadow: 0 10px 25px rgba(0,0,0,0.05);
#         margin-top: 20px; line-height: 1.7; font-family: 'Inter', sans-serif;
#     }
#     .email-box {
#         background-color: #f0fdf4; padding: 20px; border-radius: 8px;
#         border: 1px solid #bbf7d0; font-family: 'Courier New', monospace;
#         color: #166534; white-space: pre-wrap;
#     }
# </style>
# """, unsafe_allow_html=True)

# # ==============================================================================
# # 2. CORE ENGINES: SEARCH & ANALYSIS
# # ==============================================================================

# def search_serpapi(keyword, api_key):
#     """Bypasses Google CSE restrictions - No 'Entire Web' toggle needed"""
#     try:
#         params = {
#             "q": keyword,
#             "location": "India",
#             "hl": "en",
#             "gl": "in",
#             "api_key": api_key,
#             "engine": "google"
#         }
#         search = GoogleSearch(params)
#         results = search.get_dict()
        
#         output = []
#         if "organic_results" in results:
#             for item in results["organic_results"][:10]:
#                 output.append({
#                     'title': item.get('title'),
#                     'url': item.get('link'),
#                     'desc': item.get('snippet')
#                 })
#         return output
#     except Exception as e:
#         st.error(f"SerpApi Error: {str(e)}")
# #         return []

# def analyze_page_assets(url):
#     """Scrapes content and calculates Turacoz-specific SEO/GEO Scores"""
#     data = {"Name": "", "SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "clean_text": "", "title_tag": ""}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=12, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
        
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2', 'h3']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         title = soup.find('title')
#         data['title_tag'] = title.string.strip() if title else "Scientific Content"
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text[:3000] if text else "" 
#         data['Word Count'] = len(text.split()) if text else 0
        
#         if data['Word Count'] > 0:
#             data['SEO Score'] = int(min(40, (data['Word Count']/1500 * 40)) + min(60, (data['H2 Count']*5)))
#             data['GEO Score'] = int(min(50, (data['List Count']*2.5)) + min(50, (data['H2 Count']*4)))
#     except: pass
#     return data

# # ==============================================================================
# # 3. SIDEBAR: DYNAMIC MULTI-MODE SELECTOR
# # ==============================================================================
# with st.sidebar:
#     st.header("⚙️ Multi-Mode Control")
#     # Multi-AI Selector as requested by manager
#     ai_choice = st.selectbox("Select AI Model", ["Gemini 2.5 Flash", "Gemini 3.0 Pro", "OpenAI GPT-4o"])
    
#     st.divider()
#     gemini_key = st.text_input("Gemini API Key", type="password")
#     serp_key = st.text_input("SerpApi Key", type="password", help="Get your key at serpapi.com")
    
#     if ai_choice == "OpenAI GPT-4o":
#         openai_key = st.text_input("OpenAI API Key", type="password")

#     st.info(f"Active Mode: {ai_choice} + SerpApi 🟢")

# # ==============================================================================
# # 4. MAIN DASHBOARD
# # ==============================================================================
# st.markdown('<div class="main-title">Turacoz Strategic Intelligence</div>', unsafe_allow_html=True)
# tab1, tab2 = st.tabs(["🔍 On-Page Audit", "📧 Outreach Agent"])

# # --- TAB 1: ON-PAGE ---
# with tab1:
#     c1, c2 = st.columns(2)
#     with c1: my_url = st.text_input("📍 Turacoz Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
#     with c2: keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")

#     if st.button("🚀 Run Comprehensive Audit", type="primary"):
#         if not gemini_key or not serp_key:
#             st.error("⚠️ Missing API Keys in Sidebar.")
#         else:
#             with st.status("🕵️ Mining Market Leaders via SerpApi...", expanded=True) as status:
#                 # 1. Unrestricted Search
#                 competitors = search_serpapi(keyword, serp_key)
#                 if not competitors:
#                     st.error("❌ SerpApi returned no results. Check your key.")
#                     st.stop()
                
#                 # 2. Analyze Our Site
#                 my_data = analyze_page_assets(my_url)
#                 all_data = [{**my_data, "Name": "Turacoz", "Role": "Us"}]
#                 comp_blob = ""
                
#                 # 3. Analyze Competitors
#                 for i, c in enumerate(competitors[:3]):
#                     status.write(f"Scraping Leader #{i+1}: {c['title']}...")
#                     c_data = analyze_page_assets(c['url'])
#                     if c_data:
#                         c_data.update({"Name": c['title'][:25], "Role": "Competitor"})
#                         all_data.append(c_data)
#                         comp_blob += f"\nCOMPETITOR {i+1}: {c['title']}\nTEXT: {c_data['clean_text']}\n"
                
#                 # 4. AI Strategic Report
#                 genai.configure(api_key=gemini_key)
#                 # Ensure we use the working 2.5 flash model
#                 model_name = "gemini-2.5-flash" if ai_choice == "Gemini 2.5 Flash" else "gemini-3.0-pro-latest"
#                 model = genai.GenerativeModel(model_name)
                
#                 prompt = f"ACT AS: Sarayu, Senior SEO Lead. Keyword: {keyword}. Comp data: {comp_blob[:8000]}"
#                 report = model.generate_content(prompt).text
#                 status.update(label="✅ Audit Complete!", state="complete")

#             st.subheader("📝 Strategic Action Plan")
#             st.markdown(f'<div class="strategy-box">{report}</div>', unsafe_allow_html=True)
#             st.subheader("📊 Comparative Metrics")
#             st.dataframe(pd.DataFrame(all_data)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count", "List Count"]], use_container_width=True)

# # --- TAB 2: OUTREACH ---
# with tab2:
#     comp_domain = st.text_input("Mining Backlinks for Competitor", "propharmagroup.com")
    
#     if st.button("📧 Generate Outreach Campaign"):
#         with st.status("📧 Mining Link Mentions...", expanded=True) as status:
#             query = f'"{comp_domain}" "{keyword}" -site:{comp_domain}'
#             leads = search_serpapi(query, serp_key)
            
#             genai.configure(api_key=gemini_key)
#             model = genai.GenerativeModel("gemini-2.5-flash")
            
#             for lead in leads[:3]:
#                 pitch = model.generate_content(f"Write a scientific guest post pitch to {lead['url']} from Sarayu at Turacoz regarding {keyword}.").text
#                 with st.expander(f"Lead: {lead['title']}"):
#                     st.markdown(f'<div class="email-box">{pitch}</div>', unsafe_allow_html=True)
#             status.update(label="✅ Campaign Ready!", state="complete")


import streamlit as st
import google.generativeai as genai
import trafilatura
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

# Safe Import for OpenAI to prevent crashes
try:
    from openai import OpenAI
except ImportError:
    pass

# ==========================================
# 1. PAGE CONFIG & SESSION STATE
# ==========================================
st.set_page_config(page_title="Turacoz Strategic Intelligence", layout="wide")

if "audit_report" not in st.session_state:
    st.session_state.audit_report = None
if "audit_scorecard" not in st.session_state:
    st.session_state.audit_scorecard = None

# ==========================================
# 2. MULTI-MODE ENGINES (Dynamic Bridges)
# ==========================================

def run_search(query, mode, key, cx=None):
    """Dynamic Search: Switches between Google CSE and Serper.ai"""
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
            url = f"https://www.googleapis.com/customsearch/v1?key={key}&cx={cx}&q={query}&num=5&safe=off"
            data = requests.get(url, timeout=10).json()
            if 'items' in data:
                for i in data['items']:
                    results.append({'title': i.get('title'), 'url': i.get('link'), 'desc': i.get('snippet', '')})
        return results
    except Exception: return []

def run_ai(provider, key, prompt):
    """Multi-User AI Bridge: Support for Gemini 2.0 and OpenAI"""
    try:
        if "Gemini" in provider:
            genai.configure(api_key=key)
            model = genai.GenerativeModel('gemini-2.0-flash')
            return model.generate_content(prompt).text
        else:
            client = OpenAI(api_key=key)
            resp = client.chat.completions.create(model="gpt-4o", messages=[{"role":"user","content":prompt}])
            return resp.choices[0].message.content
    except Exception as e:
        return f"AI Provider Error: {str(e)}"

# ==========================================
# 3. SIDEBAR (User Settings)
# ==========================================
with st.sidebar:
    st.header("👤 User Configuration")
    ai_choice = st.selectbox("AI Model Provider", ["Gemini 2.0 Flash", "OpenAI GPT-4o"])
    ai_key = st.text_input(f"{ai_choice} API Key", type="password")
    
    st.divider()
    
    search_choice = st.selectbox("Search Provider", ["Serper.ai (Fully Dynamic)", "Google CSE (Legacy)"])
    search_key = st.text_input(f"{search_choice} API Key", type="password")
    cx_id = st.text_input("CX ID (Google Only)") if "Google" in search_choice else ""

# ==========================================
# 4. MAIN DASHBOARD
# ==========================================
st.title("🚀 Turacoz Strategic Intelligence")
st.markdown("##### Multi-User Dynamic Audit Dashboard")

my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")

if st.button("🚀 Run Competitive Analysis", type="primary"):
    if not ai_key or not search_key:
        st.error("🚨 Please enter keys in the sidebar.")
    else:
        with st.status("🕵️ Agent Sarayu analyzing market...", expanded=True) as status:
            # 1. Search
            status.write(f"• Finding competitors via {search_choice}...")
            comps = run_search(keyword, search_choice, search_key, cx_id)
            if not comps: st.stop()

            # 2. Scrape & Squeeze
            status.write("• Scouring competitor intelligence...")
            comp_blob = ""
            scorecard = []
            
            for c in comps[:2]:
                status.write(f"  • Scraping: {c['title']}...")
                downloaded = trafilatura.fetch_url(c['url'])
                text = trafilatura.extract(downloaded) if downloaded else ""
                # Squeeze to 2000 chars to avoid quota errors
                comp_blob += f"\nComp: {c['title']}\nContent: {text[:2000]}\n"
                scorecard.append({"Competitor": c['title'], "Words": len(text.split())})

            # 3. AI Generation
            status.write(f"• Consulting {ai_choice} for strategy...")
            prompt = f"Act as SEO Lead. Compare {my_url} vs these competitors for '{keyword}': {comp_blob}. Provide a Verdict and Keyword Gap table."
            st.session_state.audit_report = run_ai(ai_choice, ai_key, prompt)
            st.session_state.audit_scorecard = scorecard
            status.update(label="Analysis Complete!", state="complete")

# Display Results (Prevents blank screen after run)
if st.session_state.audit_report:
    st.subheader("📝 Strategic Audit Report")
    st.markdown(st.session_state.audit_report)
    st.subheader("📊 Comparative Word Count")
    st.table(pd.DataFrame(st.session_state.audit_scorecard))