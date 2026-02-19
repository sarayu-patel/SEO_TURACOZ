# import streamlit as st
# import google.generativeai as genai
# import requests
# from bs4 import BeautifulSoup

# # ==========================================
# # ⚙️ CONFIGURATION
# # ==========================================
# st.set_page_config(page_title="On-Page SEO Audit", page_icon="🔍", layout="wide")
# st.title("🔍 On-Page SEO Analyzer")

# # 1. Get Keys
# if "GEMINI_API_KEY" in st.session_state:
#     genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
# else:
#     st.warning("⚠️ Gemini Key missing in Session.")

# # ==========================================
# # 🛠️ HELPER: ROBUST SCRAPER
# # ==========================================
# def analyze_url(url):
#     # 1. Add "Fake Browser" Headers to avoid 403 Forbidden
#     headers = {
#         'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
#         'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
#         'Accept-Language': 'en-US,en;q=0.5'
#     }
    
#     try:
#         if not url.startswith("http"):
#             url = "https://" + url
            
#         response = requests.get(url, headers=headers, timeout=15)
        
#         if response.status_code != 200:
#             return None, f"❌ Website Blocked Us (Status: {response.status_code})"
            
#         soup = BeautifulSoup(response.content, 'html.parser')
        
#         # Extract Data
#         title = soup.title.string.strip() if soup.title else "No Title"
        
#         meta_desc = ""
#         meta = soup.find('meta', attrs={'name': 'description'})
#         if meta: meta_desc = meta.get('content', '')
            
#         h1s = [h.get_text().strip() for h in soup.find_all('h1')]
        
#         text = soup.get_text(separator=' ')
#         word_count = len(text.split())
        
#         return {
#             "url": url,
#             "title": title,
#             "meta_desc": meta_desc,
#             "h1_list": h1s,
#             "word_count": word_count,
#             "raw_text": text[:3000]
#         }, "Success"
        
#     except Exception as e:
#         return None, f"Error: {str(e)}"

# # ==========================================
# # 🧠 AI ANALYSIS
# # ==========================================
# def get_ai_advice(data):
#     try:
#         model = genai.GenerativeModel('gemini-2.5-flash')
#         prompt = f"""
#         Audit this SEO Data for {data['url']}:
#         - Title: {data['title']}
#         - H1s: {data['h1_list']}
#         - Word Count: {data['word_count']}
        
#         Provide 3 specific improvements in bullet points.
#         """
#         response = model.generate_content(prompt)
#         return response.text
#     except:
#         return "AI Service Unavailable."

# # ==========================================
# # 🖥️ UI
# # ==========================================
# url = st.text_input("Enter URL to Audit:", "https://turacoz.com")

# if st.button("🚀 Audit Page"):
#     with st.spinner("🕷️ Crawling..."):
#         data, status = analyze_url(url)
        
#         if status != "Success":
#             st.error(status)
#         else:
#             st.success("✅ Page Scraped Successfully!")
            
#             c1, c2, c3 = st.columns(3)
#             c1.metric("Word Count", data['word_count'])
#             c2.metric("Title Length", len(data['title']))
#             c3.metric("H1 Tags", len(data['h1_list']))
            
#             st.subheader("🤖 AI Recommendations")
#             st.write(get_ai_advice(data))

# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time
# import datetime
# from google.generativeai.types import HarmCategory, HarmBlockThreshold

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 🛠️ UTILITY: SAFE API CALLER (Handles 429 Quota Error)
# # ==============================================================================
# def safe_generate_content(model, prompt):
#     """
#     Tries to generate content. If Quota is hit (429), it waits 60 seconds and retries.
#     """
#     max_retries = 3
#     for attempt in range(max_retries):
#         try:
#             response = model.generate_content(prompt)
#             return response.text
#         except Exception as e:
#             err_msg = str(e)
#             if "429" in err_msg or "ResourceExhausted" in err_msg:
#                 st.warning(f"⏳ Quota Limit Hit (Attempt {attempt+1}/{max_retries}). Waiting 60s to retry...")
#                 time.sleep(60)
#             else:
#                 st.error(f"❌ API Error: {err_msg}")
#                 return None
#     return "⚠️ AI failed to generate after multiple retries due to Quota limits."

# # ==============================================================================
# # 1. PAGE CONFIGURATION
# # ==============================================================================
# st.set_page_config(page_title="Turacoz On-Page Audit", page_icon="🔍", layout="wide")

# st.markdown("""
# <style>
#     .strategy-box { background-color: #ffffff; padding: 25px; border-radius: 10px; border-left: 5px solid #2563eb; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-bottom: 20px; font-family: 'Segoe UI', sans-serif; }
#     .comp-card { background-color: white; padding: 12px; margin-bottom: 8px; border: 1px solid #e2e8f0; border-radius: 6px; }
#     .stMetric { background-color: #ffffff; padding: 10px; border-radius: 5px; border: 1px solid #e2e8f0; }
# </style>
# """, unsafe_allow_html=True)

# # ==============================================================================
# # 2. HELPER FUNCTIONS
# # ==============================================================================

# def search_google_official(keyword, api_key, cx_id):
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         params = {'key': api_key, 'cx': cx_id, 'q': keyword, 'num': 10, 'gl': 'in'}
#         response = requests.get(url, params=params)
#         data = response.json()
#         results = []
#         if 'items' in data:
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "linkedin.com", "facebook.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if any(bad in link for bad in ignored): continue
#                 results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#         return results
#     except: return []

# def analyze_page_assets(url):
#     data = {"Name": url[:30], "SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0, "clean_text": "", "title_tag": ""}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"}
#         response = requests.get(url, headers=headers, timeout=12, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
        
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
#         data['title_tag'] = soup.title.string.strip() if soup.title else "No Title Found"
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text
#         words = text.split()
#         data['Word Count'] = len(words)
        
#         if len(words) > 0:
#             data['SEO Score'] = int(min(40, (len(words)/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4)))
#             data['GEO Score'] = int(min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3)))
#     except: pass
#     return data

# # ==============================================================================
# # 3. UI DASHBOARD
# # ==============================================================================
# st.title("🔍 Turacoz On-Page Auditor")

# with st.sidebar:
#     st.header("⚙️ API Configuration")
#     gemini_key = st.text_input("Gemini API Key", type="password")
#     google_key = st.text_input("Google API Key", type="password")
#     google_cx = st.text_input("Search Engine ID (CX)")
#     st.info("💡 Note: Flash 2.5 Free Tier has a limit of 50 requests per day.")

# my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")

# if st.button("🚀 Run Competitive Audit", type="primary"):
#     if not gemini_key or not google_key:
#         st.error("⚠️ Please enter your API keys in the sidebar.")
#     else:
#         genai.configure(api_key=gemini_key)
#         model = genai.GenerativeModel('gemini-2.5-flash')
        
#         with st.status("🕵️ Researching Competitors...", expanded=True) as status:
#             # 1. Search
#             status.write("Searching Google for market leaders...")
#             competitors = search_google_official(keyword, google_key, google_cx)
            
#             # 2. Scrape Us
#             status.write("Analyzing Turacoz page metrics...")
#             my_data = analyze_page_assets(my_url)
#             my_data["Name"] = "TURCOZ (Us)"
            
#             all_data = [my_data]
#             comp_blob = ""
            
#             # 3. Scrape Competitors
#             for i, c in enumerate(competitors[:3]):
#                 status.write(f"Scraping Competitor #{i+1}: {c['title']}...")
#                 c_data = analyze_page_assets(c['url'])
#                 c_data["Name"] = c['title'][:25]
#                 all_data.append(c_data)
#                 comp_blob += f"\nCOMPETITOR #{i+1}: {c['title']}\nTITLE: {c_data['title_tag']}\nTEXT: {c_data['clean_text'][:5000]}\n"
            
#             # 4. Generate AI Report
#             status.write("Synthesizing Strategic Action Plan...")
#             prompt = f"""
#             ACT AS: Senior SEO Strategist. 
#             CONTEXT: We are Turacoz. We want to beat the top 3 competitors for '{keyword}'.
            
#             OUR DATA:
#             - Title: {my_data['title_tag']}
#             - Word Count: {my_data['Word Count']}
#             - Structure: {my_data['H2 Count']} headers, {my_data['List Count']} lists.
            
#             COMPETITOR DATA:
#             {comp_blob}
            
#             TASK: 
#             1. VERDICT: Why are they winning? (2 sentences).
#             2. TOP CHANGES: List 3 specific things to add to our content.
#             3. KEYWORD GAP: Create a table of keywords they use that we missed.
#             """
            
#             # USE THE SAFE RETRY CALL
#             report = safe_generate_content(model, prompt)
            
#             status.update(label="✅ Audit Complete!", state="complete")

#         # --- RESULTS DISPLAY ---
#         st.subheader("📝 AI Strategic Action Plan")
#         st.markdown(f'<div class="strategy-box">{report}</div>', unsafe_allow_html=True)
        
#         st.subheader("📊 Comparative Metrics Scorecard")
#         df = pd.DataFrame(all_data)
#         st.dataframe(df[["Name", "SEO Score", "GEO Score", "Word Count", "H2 Count", "List Count"]], use_container_width=True)

#         st.download_button("📥 Download Report", str(report), file_name=f"Turacoz_Audit_{datetime.date.today()}.md")







# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# from google.generativeai.types import HarmCategory, HarmBlockThreshold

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
#     if not url: return None
#     data = {"Name": "", "Role": "", "SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0, "clean_text": "", "title_tag": ""}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=10, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text if text else ""
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
#         if len(words) > 0:
#             seo_points = min(40, (len(words)/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4))
#             data['SEO Score'] = int(seo_points)
#             geo_points = min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3)) + min(20, (len(words)/1500*20))
#             data['GEO Score'] = int(geo_points)
#     except: pass
#     return data

# def generate_prescriptive_report(api_key, my_data, comp_blob, keyword, top_competitor_name):
#     try:
#         genai.configure(api_key=api_key)
#         model = genai.GenerativeModel('gemini-2.5-flash')
#         prompt = f"""ACT AS: Senior SEO Strategist. OBJECTIVE: We are losing to "{top_competitor_name}" for keyword "{keyword}".
#         OUR DATA: Title: "{my_data['title_tag']}", Words: {my_data['Word Count']}, Lists: {my_data['List Count']}.
#         COMPETITOR DATA: {comp_blob[:12000]}
#         TASK: Write a Action Plan with Verdict, Exact Changes, Keyword Table, and GEO Visibility Check."""
#         response = model.generate_content(prompt)
#         return response.text if response.parts else "⚠️ AI Generation Failed."
#     except Exception as e: return f"Error: {str(e)}"

# # ==============================================================================
# # 🖥️ UI (ON-PAGE AUDIT)
# # ==============================================================================
# st.title("Turacoz Strategic Intelligence")
# st.markdown("##### 🚀 Head-to-Head Competitive Audit")

# # Pull keys from Session State (Homepage)
# gemini_key = st.session_state.get("GEMINI_API_KEY", "")
# google_key = st.session_state.get("GOOGLE_API_KEY", "")
# google_cx = st.session_state.get("GOOGLE_CX_ID", "")

# c1, c2, c3 = st.columns([3, 3, 1])
# with c1: my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2: keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
# with c3: run_btn = st.button("🚀 Run Audit", type="primary")

# if run_btn:
#     if not gemini_key or not google_key:
#         st.error("⚠️ Please enter API Keys in the Sidebar of the Home page.")
#     else:
#         with st.status("🕵️ Agent is Analyzing Market Data...", expanded=True) as status:
#             competitors = search_google_official(keyword, google_key, google_cx)
#             final_comps = [c for c in competitors if my_url not in c['url']]
#             my_data = analyze_page_assets(my_url, keyword)
#             my_data['Role'] = "Turacoz (Us)"
#             my_data['Name'] = "Turacoz"
#             all_data = [my_data]
#             comp_blob = ""
#             for i, c in enumerate(final_comps[:3]):
#                 c_data = analyze_page_assets(c['url'], keyword)
#                 if c_data:
#                     c_data['Role'] = "Competitor"
#                     c_data['Name'] = c['title'][:30]
#                     all_data.append(c_data)
#                     comp_blob += f"\nCOMPETITOR #{i+1} ({c['title']}):\nTITLE: {c_data['title_tag']}\nTEXT: {c_data['clean_text'][:6000]}\n"
#             report = generate_prescriptive_report(gemini_key, my_data, comp_blob, keyword, final_comps[0]['title'])
#             status.update(label="Analysis Complete", state="complete")

#         st.subheader("📝 Strategic Action Plan")
#         st.markdown(f'<div class="strategy-box">{report}</div>', unsafe_allow_html=True)
#         st.dataframe(pd.DataFrame(all_data)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count", "List Count"]], use_container_width=True)



# import streamlit as st
# import google.generativeai as genai
# from groq import Groq  # <--- Added for Failover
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
# # 🛠️ UTILITY: SAFE API CALLER (Handles 429 Quota & Groq Failover)
# # ==============================================================================
# def safe_generate_prescriptive(api_key, groq_key, prompt):
#     """
#     Tries Gemini. If 429 (Quota) is hit, it retries. 
#     If Gemini still fails, it switches to Groq.
#     """
#     max_retries = 2
#     # 1. Try Gemini with internal retry for transient 429s
#     for attempt in range(max_retries):
#         try:
#             genai.configure(api_key=api_key)
#             model = genai.GenerativeModel('gemini-2.5-flash')
#             response = model.generate_content(prompt)
#             return response.text if response.parts else "⚠️ AI Generation Failed."
#         except Exception as e:
#             err_msg = str(e)
#             if ("429" in err_msg or "quota" in err_msg.lower()) and attempt < max_retries - 1:
#                 time.sleep(5) # Short wait before retry
#                 continue
            
#             # 2. FAILOVER TO GROQ
#             if groq_key:
#                 try:
#                     client = Groq(api_key=groq_key)
#                     chat_completion = client.chat.completions.create(
#                         messages=[{"role": "user", "content": prompt}],
#                         model="llama-3.3-70b-versatile",
#                     )
#                     return chat_completion.choices[0].message.content
#                 except Exception as groq_err:
#                     return f"❌ Both Gemini and Groq failed. Error: {groq_err}"
#             return f"❌ Gemini Error: {err_msg}"
#     return "⚠️ AI failed to generate content."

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
#     if not url: return None
#     data = {"Name": "", "Role": "", "SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0, "clean_text": "", "title_tag": ""}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=10, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text if text else ""
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
#         if len(words) > 0:
#             seo_points = min(40, (len(words)/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4))
#             data['SEO Score'] = int(seo_points)
#             geo_points = min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3)) + min(20, (len(words)/1500*20))
#             data['GEO Score'] = int(geo_points)
#     except: pass
#     return data

# # ==============================================================================
# # 🖥️ UI (ON-PAGE AUDIT)
# # ==============================================================================
# st.title("Turacoz Strategic Intelligence")
# st.markdown("##### 🚀 Head-to-Head Competitive Audit")

# # Pull keys from Session State (Homepage)
# gemini_key = st.session_state.get("GEMINI_API_KEY", "")
# groq_key = st.session_state.get("GROQ_API_KEY", "") # <--- Added for Backup
# google_key = st.session_state.get("GOOGLE_API_KEY", "")
# google_cx = st.session_state.get("GOOGLE_CX_ID", "")

# c1, c2, c3 = st.columns([3, 3, 1])
# with c1: my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2: keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
# with c3: run_btn = st.button("🚀 Run Audit", type="primary")

# if run_btn:
#     if not gemini_key or not google_key:
#         st.error("⚠️ Please enter API Keys in the Sidebar of the Home page.")
#     else:
#         with st.status("🕵️ Agent is Analyzing Market Data...", expanded=True) as status:
#             competitors = search_google_official(keyword, google_key, google_cx)
            
#             # --- CRITICAL FIX: CHECK IF COMPETITORS EXIST ---
#             if not competitors:
#                 st.error("❌ No competitors found. Check your CX ID or API Key.")
#                 st.stop()
            
#             final_comps = [c for c in competitors if my_url not in c['url']]
#             my_data = analyze_page_assets(my_url, keyword)
#             my_data['Role'] = "Turacoz (Us)"
#             my_data['Name'] = "Turacoz"
#             all_data = [my_data]
#             comp_blob = ""
            
#             for i, c in enumerate(final_comps[:3]):
#                 status.write(f"Scraping Competitor #{i+1}: {c['title']}...")
#                 c_data = analyze_page_assets(c['url'], keyword)
#                 if c_data:
#                     c_data['Role'] = "Competitor"
#                     c_data['Name'] = c['title'][:30]
#                     all_data.append(c_data)
#                     comp_blob += f"\nCOMPETITOR #{i+1} ({c['title']}):\nTITLE: {c_data['title_tag']}\nTEXT: {c_data['clean_text'][:6000]}\n"
            
#             status.write("Generating Strategic Action Plan...")
#             prompt = f"""ACT AS: Senior SEO Strategist. OBJECTIVE: We are losing to "{final_comps[0]['title']}" for keyword "{keyword}".
#             OUR DATA: Title: "{my_data['title_tag']}", Words: {my_data['Word Count']}, Lists: {my_data['List Count']}.
#             COMPETITOR DATA: {comp_blob[:12000]}
#             TASK: Write a Action Plan with Verdict, Exact Changes, Keyword Table, and GEO Visibility Check."""
            
#             # USE THE SAFE FAILOVER CALL
#             report = safe_generate_prescriptive(gemini_key, groq_key, prompt)
#             status.update(label="Analysis Complete", state="complete")

#         st.subheader("📝 Strategic Action Plan")
#         st.markdown(f'<div class="strategy-box">{report}</div>', unsafe_allow_html=True)
#         st.subheader("📊 Comparative Metrics Scorecard")
#         st.dataframe(pd.DataFrame(all_data)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count", "List Count"]], use_container_width=True)



# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 🛠️ HELPER FUNCTIONS (REPAIRED FOR 2026)
# # ==============================================================================

# def search_google_official(keyword, api_key, cx_id):
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         # 2026 FIX: Explicitly setting safe=off and filter=0 to bypass restrictions
#         params = {
#             'key': api_key, 
#             'cx': cx_id, 
#             'q': keyword, 
#             'num': 10, 
#             'gl': 'in',
#             'safe': 'off',
#             'filter': '0'
#         }
#         response = requests.get(url, params=params)
#         data = response.json()
        
#         # This will now display the exact error if the Handshake isn't done
#         if "error" in data:
#             st.error(f"Google API Error: {data['error']['message']}")
#             return []

#         results = []
#         if 'items' in data:
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "linkedin.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if not any(bad in link for bad in ignored):
#                     results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#         return results
#     except Exception as e:
#         return []

# def analyze_page_assets(url, keyword=""):
#     if not url: return None
#     data = {"Name": "", "Role": "", "SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0, "clean_text": "", "title_tag": ""}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=10, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text if text else ""
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
        
#         if len(words) > 0:
#             seo_points = min(40, (len(words)/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4))
#             data['SEO Score'] = int(seo_points)
#             geo_points = min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3))
#             data['GEO Score'] = int(geo_points)
#     except: pass
#     return data

# # ==============================================================================
# # 🖥️ UI (ON-PAGE AUDIT)
# # ==============================================================================
# st.title("Turacoz Strategic Intelligence")
# st.markdown("##### 🚀 Head-to-Head Competitive Audit")

# gemini_key = st.session_state.get("GEMINI_API_KEY", "")
# google_key = st.session_state.get("GOOGLE_API_KEY", "")
# google_cx = st.session_state.get("GOOGLE_CX_ID", "")

# c1, c2, c3 = st.columns([3, 3, 1])
# with c1: my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2: keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
# with c3: run_btn = st.button("🚀 Run Audit", type="primary")

# if run_btn:
#     if not gemini_key or not google_key:
#         st.error("⚠️ Please enter API Keys in the Sidebar of the Home page.")
#     else:
#         with st.status("🕵️ Agent is Analyzing Market Data...", expanded=True) as status:
#             competitors = search_google_official(keyword, google_key, google_cx)
            
#             if not competitors:
#                 st.error("❌ Still no results. Ensure you added the *.com/* wildcard in your CSE Panel.")
#                 st.stop()
            
#             final_comps = [c for c in competitors if my_url not in c['url']]
#             my_data = analyze_page_assets(my_url, keyword)
#             my_data['Role'] = "Turacoz (Us)"
#             my_data['Name'] = "Turacoz"
#             all_data = [my_data]
#             comp_blob = ""
            
#             for i, c in enumerate(final_comps[:3]):
#                 status.write(f"Scraping Competitor #{i+1}: {c['title']}...")
#                 c_data = analyze_page_assets(c['url'], keyword)
#                 if c_data:
#                     c_data['Role'] = "Competitor"
#                     c_data['Name'] = c['title'][:30]
#                     all_data.append(c_data)
#                     comp_blob += f"\nCOMPETITOR #{i+1} ({c['title']}):\nTITLE: {c_data['title_tag']}\nTEXT: {c_data['clean_text'][:6000]}\n"
            
#             status.write("Generating Strategic Action Plan...")
#             genai.configure(api_key=gemini_key)
#             model = genai.GenerativeModel('gemini-1.5-flash')
#             prompt = f"ACT AS: Senior SEO Strategist. Objective: Beat competitors for '{keyword}'. My title: {my_data['title_tag']}. Comp data: {comp_blob[:8000]}"
#             report = model.generate_content(prompt).text
#             status.update(label="Analysis Complete", state="complete")

#         st.subheader("📝 Strategic Action Plan")
#         st.write(report)
#         st.subheader("📊 Comparative Metrics Scorecard")
#         st.dataframe(pd.DataFrame(all_data)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count", "List Count"]], use_container_width=True)







# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time

# # Disable SSL warnings
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 🛠️ HELPER FUNCTIONS
# # ==============================================================================

# def search_google_official(keyword, api_key, cx_id):
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         params = {
#             'key': api_key, 
#             'cx': cx_id, 
#             'q': keyword, 
#             'num': 10, 
#             'gl': 'in',
#             'safe': 'off',
#             'filter': '0'
#         }
#         response = requests.get(url, params=params)
#         data = response.json()
        
#         if "error" in data:
#             st.error(f"Google API Error: {data['error']['message']}")
#             return []

#         results = []
#         if 'items' in data:
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "linkedin.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if not any(bad in link for bad in ignored):
#                     results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#         return results
#     except Exception:
#         return []

# def analyze_page_assets(url, keyword=""):
#     if not url: return None
#     data = {"Name": "", "Role": "", "SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0, "clean_text": "", "title_tag": ""}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         response = requests.get(url, headers=headers, timeout=10, verify=False)
#         soup = BeautifulSoup(response.content, 'html.parser')
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
#         title = soup.find('title')
#         data['title_tag'] = title.string if title else "No Title Found"
        
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
#         data['clean_text'] = text if text else ""
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
        
#         if len(words) > 0:
#             seo_points = min(40, (len(words)/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4))
#             data['SEO Score'] = int(seo_points)
#             geo_points = min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3))
#             data['GEO Score'] = int(geo_points)
#     except: pass
#     return data

# # ==============================================================================
# # 🖥️ UI (ON-PAGE AUDIT)
# # ==============================================================================
# st.title("Turacoz Strategic Intelligence")
# st.markdown("##### 🚀 Head-to-Head Competitive Audit")

# gemini_key = st.session_state.get("GEMINI_API_KEY", "")
# google_key = st.session_state.get("GOOGLE_API_KEY", "")
# google_cx = st.session_state.get("GOOGLE_CX_ID", "")

# c1, c2, c3 = st.columns([3, 3, 1])
# with c1: my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2: keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
# with c3: run_btn = st.button("🚀 Run Audit", type="primary")

# if run_btn:
#     if not gemini_key or not google_key:
#         st.error("⚠️ Please enter API Keys in the Sidebar of the Home page.")
#     else:
#         with st.status("🕵️ Agent is Analyzing Market Data...", expanded=True) as status:
#             competitors = search_google_official(keyword, google_key, google_cx)
            
#             if not competitors:
#                 st.error("❌ No results. Check your Google CSE settings.")
#                 st.stop()
            
#             final_comps = [c for c in competitors if my_url not in c['url']]
#             my_data = analyze_page_assets(my_url, keyword)
#             my_data['Role'] = "Turacoz (Us)"
#             my_data['Name'] = "Turacoz"
#             all_data = [my_data]
#             comp_blob = ""
            
#             for i, c in enumerate(final_comps[:3]):
#                 status.write(f"Scraping Competitor #{i+1}: {c['title']}...")
#                 c_data = analyze_page_assets(c['url'], keyword)
#                 if c_data:
#                     c_data['Role'] = "Competitor"
#                     c_data['Name'] = c['title'][:30]
#                     all_data.append(c_data)
#                     comp_blob += f"\nCOMPETITOR #{i+1} ({c['title']}):\nTITLE: {c_data['title_tag']}\nTEXT: {c_data['clean_text'][:5000]}\n"
            
#             status.write("Generating Strategic Action Plan...")
#             genai.configure(api_key=gemini_key)
            
#             # --- FALLBACK MODEL LOGIC (REPAIRED FOR 2026) ---
#             available_models = [
#                 'gemini-3-pro-preview',   
#                 'gemini-2.5-pro',         
#                 'gemini-1.5-pro-latest',  
#                 'gemini-3-flash-preview', 
#                 'gemini-1.5-flash-latest'
#             ]
            
#             report = ""
#             prompt = f"ACT AS: Senior SEO Strategist. Objective: Beat competitors for '{keyword}'. My title: {my_data['title_tag']}. Comp data: {comp_blob[:8000]}"
            
#             # Safety settings to prevent medical blocks
#             safety_settings = [
#                 {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
#                 {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
#                 {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
#                 {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"}
#             ]

#             for model_name in available_models:
#                 try:
#                     status.write(f"Trying AI model: {model_name}...")
#                     model = genai.GenerativeModel(model_name, safety_settings=safety_settings)
#                     response = model.generate_content(prompt)
#                     report = response.text
#                     if report:
#                         status.write(f"✅ Success with {model_name}")
#                         break
#                 except Exception as e:
#                     status.write(f"⚠️ {model_name} failed. Moving to next...")
#                     continue
            
#             if not report:
#                 report = "AI generation failed across all available models. Please check your API quota."
            
#             status.update(label="Analysis Complete", state="complete")

#         st.subheader("📝 Strategic Action Plan")
#         st.write(report)
#         st.subheader("📊 Comparative Metrics Scorecard")
#         st.dataframe(pd.DataFrame(all_data)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count", "List Count"]], use_container_width=True)



# import streamlit as st
# from google import genai  # 🟢 2026 SDK
# from google.genai import types 
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time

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
#     }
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
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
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
#         if 'error' in data:
#             st.error(f"Search API Error: {data['error']['message']}")
#             return []
#         results = []
#         if 'items' in data:
#             ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "linkedin.com"]
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if any(bad in link for bad in ignored): continue
#                 results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#         return results
#     except Exception:
#         return []

# def analyze_page_assets(url, keyword=""):
#     if not url: return None
#     data = {"Name": "", "Role": "", "SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0, "clean_text": "", "title_tag": ""}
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
#         data['clean_text'] = text
#         words = text.split()
#         data['Word Count'] = len(words)
#         if len(words) > 0:
#             data['SEO Score'] = int(min(40, (len(words)/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4)))
#             data['GEO Score'] = int(min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3)))
#     except: pass
#     return data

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
#     st.title("Turacoz Strategic Intelligence")
#     st.markdown("##### 🚀 Head-to-Head Competitive Audit")
#     st.divider()

#     c1, c2, c3 = st.columns([3, 3, 1])
#     with c1: my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
#     with c2: keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
#     with c3: 
#         st.write(""); st.write("")
#         run_btn = st.button("🚀 Run Audit", type="primary")

#     if run_btn:
#         if not gemini_key or not google_key:
#             st.error("⚠️ Please enter API Keys in the Sidebar.")
#             st.stop()

#         with st.status("🕵️ Agent is Analyzing Market Data...", expanded=True) as status:
#             competitors = search_google_official(keyword, google_key, google_cx)
#             if not competitors:
#                 st.error("❌ No results found."); st.stop()

#             final_comps = [c for c in competitors if my_url not in c['url']]
#             my_data = analyze_page_assets(my_url, keyword)
#             my_data.update({'Role': "Turacoz (Us)", 'Name': "Turacoz"})
#             all_data, comp_blob = [my_data], ""

#             for i, c in enumerate(final_comps[:3]):
#                 status.write(f"Scraping Competitor #{i+1}...")
#                 c_data = analyze_page_assets(c['url'], keyword)
#                 if c_data:
#                     c_data.update({'Role': 'Competitor', 'Name': c['title'][:30]})
#                     all_data.append(c_data)
#                     comp_blob += f"\nCOMPETITOR #{i+1} ({c['title']}):\n{c_data['clean_text'][:5000]}\n"

#             # --- RESTORED SARAYU PROMPT & 2026 SDK ---
#             client = genai.Client(api_key=gemini_key)
#             models_to_try = ['gemini-3-pro-preview', 'gemini-3-flash-preview', 'gemini-2.0-flash']
            
#             top_comp_name = final_comps[0]['title']
#             prompt = f"""
#             ACT AS: Sarayu, Senior SEO Strategist at Turacoz.
#             OBJECTIVE: Strategic Gap Analysis to beat "{top_comp_name}" for "{keyword}".
            
#             OUR DATA: Title="{my_data['title_tag']}", Words={my_data['Word Count']}, Text="{my_data['clean_text'][:1500]}"
#             COMPETITOR DATA: {comp_blob[:8000]}

#             OUTPUT FORMAT (Markdown):
#             ## 1. 🚨 The Verdict: Why is {top_comp_name} Ranking #1?
#             (Compare depth and quality)
            
#             ## 2. 📝 Exact Changes for Our Page
#             * **CHANGE H1 TAG:** Currently "{my_data['title_tag']}" -> CHANGE TO: [Suggestion]
#             * **ADD THIS SECTION:** [Specific topic gap]
            
#             ## 3. ⚔️ Keyword Battleground
#             | Keyword | Their Use | Our Gap |
#             | :--- | :--- | :--- |
            
#             ## 4. 🤖 GEO (AI) Visibility Check
#             (How to win AI snippets)
#             """

#             report = ""
#             for model_id in models_to_try:
#                 try:
#                     res = client.models.generate_content(
#                         model=model_id, contents=prompt,
#                         config=types.GenerateContentConfig(safety_settings=[types.SafetySetting(category='HARM_CATEGORY_DANGEROUS_CONTENT', threshold='BLOCK_NONE')])
#                     )
#                     report = res.text
#                     if report: break
#                 except: continue

#             status.update(label="Analysis Complete", state="complete")

#         st.subheader("📝 Strategic Action Plan")
#         st.markdown(f'<div class="strategy-box">{report}</div>', unsafe_allow_html=True)
#         st.dataframe(pd.DataFrame(all_data)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count"]], use_container_width=True)

# # ==============================================================================
# # 5. MODULE B: OFF-PAGE OUTREACH (PHASE 2)
# # ==============================================================================
# elif app_mode == "Off-Page Outreach (Phase 2)":
#     st.title("🛡️ Phase 2: Context-Aware Outreach Agent")
#     c1, c2 = st.columns(2)
#     with c1:
#         keyword = st.text_input("Context Keyword", "Medical Writing")
#         my_ref_url = st.text_input("Our Reference URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
#     with c2:
#         comp_domain = st.text_input("Competitor Domain", "propharmagroup.com")
        
#     if st.button("🚀 Analyze & Pitch", type="primary"):
#         with st.status("🕵️ Agent Working...") as status:
#             my_content = analyze_page_assets(my_ref_url)
#             query = f'"{comp_domain}" "{keyword}" -site:{comp_domain} -site:linkedin.com'
#             raw_results = search_google_official(query, google_key, google_cx)
            
#             client = genai.Client(api_key=gemini_key)
#             for i, target in enumerate(raw_results[:3]):
#                 with st.expander(f"Pitch #{i+1}: {target['title']}"):
#                     # RESTORED SARAYU OUTREACH PROMPT
#                     outreach_prompt = f"ACT AS: Sarayu, SEO Lead at Turacoz. Write a contextual guest post pitch to {target['url']} regarding their mention of {comp_domain}. Use our article '{my_content['title_tag']}' as leverage."
#                     try:
#                         email = client.models.generate_content(model='gemini-2.0-flash', contents=outreach_prompt).text
#                         st.markdown(f'<div class="email-box">{email}</div>', unsafe_allow_html=True)
#                     except: st.error("AI Error")


# import streamlit as st
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import io
# import time
# from docx import Document # pip install python-docx

# # 🟢 ROBUST SDK HANDSHAKE (Fixes the 404/Import Errors)
# try:
#     from google import genai
#     from google.genai import types
#     SDK_MODE = "NEW"
# except ImportError:
#     import google.generativeai as genai
#     SDK_MODE = "OLD"

# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# # ==============================================================================
# # 🛠️ STRATEGIC HELPERS (Scoring & Word Export)
# # ==============================================================================

# def create_word_report(report_text, keyword):
#     doc = Document()
#     doc.add_heading(f"Turacoz Strategic SEO Audit: {keyword}", 0)
#     for line in report_text.split('\n'):
#         if line.startswith('##'):
#             doc.add_heading(line.replace('##', '').strip(), level=1)
#         elif line.startswith('*'):
#             doc.add_paragraph(line, style='List Bullet')
#         else:
#             doc.add_paragraph(line)
#     bio = io.BytesIO()
#     doc.save(bio)
#     return bio.getvalue()

# def search_google_official(keyword, api_key, cx_id):
#     try:
#         url = "https://www.googleapis.com/customsearch/v1"
#         params = {'key': api_key, 'cx': cx_id, 'q': keyword, 'num': 10, 'gl': 'in'}
#         response = requests.get(url, params=params, timeout=10)
#         return response.json().get('items', [])
#     except: return []

# def analyze_page_assets(url):
#     data = {"Name": "", "Role": "", "SEO Score": 0, "GEO Score": 0, "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0, "clean_text": "", "title_tag": ""}
#     try:
#         headers = {"User-Agent": "Mozilla/5.0"}
#         res = requests.get(url, headers=headers, timeout=12, verify=False)
#         soup = BeautifulSoup(res.content, 'html.parser')
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2', 'h3']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
#         data['title_tag'] = soup.find('title').string if soup.find('title') else "No Title"
        
#         raw_html = trafilatura.fetch_url(url)
#         text = trafilatura.extract(raw_html) or ""
#         data['clean_text'], data['Word Count'] = text, len(text.split())
        
#         # 📈 ADVANCED SCORING LOGIC (GEO/SEO)
#         if data['Word Count'] > 0:
#             # SEO: Focuses on authority, length, and hierarchy
#             data['SEO Score'] = int(min(40, (data['Word Count']/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4)))
#             # GEO: Focuses on scannability and structure for AI engines
#             data['GEO Score'] = int(min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3)) + min(20, (data['Word Count']/1500*20)))
#     except: pass
#     return data

# # ==============================================================================
# # 🖥️ UI & BRANDING
# # ==============================================================================
# st.set_page_config(page_title="Turacoz Strategic Intelligence", layout="wide")
# st.markdown("""
# <style>
#     .strategy-box { background-color: #ffffff; padding: 30px; border-radius: 12px; border-left: 6px solid #2563eb; box-shadow: 0 10px 25px rgba(0,0,0,0.05); }
#     .comp-card { background-color: white; padding: 15px; border-radius: 8px; border: 1px solid #e2e8f0; border-top: 4px solid #2563eb; margin-bottom: 10px; height: 165px; overflow: hidden; }
#     .comp-card a { color: #2563eb; font-weight: bold; text-decoration: none; }
# </style>
# """, unsafe_allow_html=True)

# with st.sidebar:
#     st.header("⚙️ Configuration")
#     gemini_key = st.text_input("Gemini API Key", type="password")
#     google_key = st.text_input("Google API Key", type="password")
#     google_cx = st.text_input("Search ID (CX)")
#     st.info("Sarayu Agent: Enabled 🟢")

# st.title("Turacoz Strategic Intelligence")
# st.markdown("##### 🚀 Head-to-Head Competitive Audit & GEO Optimization")

# c1, c2, c3 = st.columns([3, 3, 1])
# with c1: my_url = st.text_input("📍 Our Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
# with c2: keyword = st.text_input("🔎 Target Keyword", "Medical Writing Services")
# with c3: 
#     st.write(""); st.write(""); run_btn = st.button("🚀 Run Audit", type="primary")

# if run_btn:
#     if not gemini_key or not google_key:
#         st.error("⚠️ Setup API Keys in the sidebar."); st.stop()

#     with st.status("🕵️ Sarayu is analyzing the SERP...", expanded=True) as status:
#         # 1. Scraping Leaderboard
#         raw_comps = search_google_official(keyword, google_key, google_cx)
#         final_comps = [c for c in raw_comps if my_url not in c['link']][:3]
        
#         my_data = analyze_page_assets(my_url)
#         my_data.update({"Role": "Turacoz (Us)", "Name": "Turacoz"})
#         all_metrics, comp_blob = [my_data], ""
        
#         for i, c in enumerate(final_comps):
#             status.write(f"• Deep-scanning Competitor #{i+1}: {c['title']}...")
#             c_metrics = analyze_page_assets(c['link'])
#             c_metrics.update({"Role": "Competitor", "Name": c['title'][:25]})
#             all_metrics.append(c_metrics)
#             comp_blob += f"\n--- COMPETITOR {i+1} ({c['title']}) ---\n{c_metrics['clean_text'][:4500]}\n"

#         # 2. THE POWER PROMPT (Sarayu Persona)
#         prompt = f"""
#         ACT AS: Sarayu, Senior SEO Strategist at Turacoz.
#         OBJECTIVE: Beat the top-ranking competitors for '{keyword}'.

#         OUR PERFORMANCE DATA:
#         - Title Tag: "{my_data['title_tag']}"
#         - Metrics: Word Count={my_data['Word Count']}, Lists={my_data['List Count']}, SEO Score={my_data['SEO Score']}, GEO Score={my_data['GEO Score']}
#         - Content Snippet: {my_data['clean_text'][:1500]}

#         COMPETITOR INTELLIGENCE:
#         {comp_blob}

#         TASK: Generate the following specific sections in strict Markdown.

#         ## 1. 🚨 The Verdict: Why are they Ranking #1?
#         Provide a high-level authority analysis. Compare {final_comps[0]['title']}'s depth against ours.

#         ## 2. 📝 Exact Website Suggestions (Prescriptive)
#         * **H1 OVERHAUL:** Suggest a high-converting Title/H1 to replace "{my_data['title_tag']}".
#         * **TOPIC GAP:** Identify 2 specific sections (medical or technical) that are missing from our content.
#         * **GEO FIX:** Suggest structural changes to improve our GEO Score of {my_data['GEO Score']}.

#         ## 3. ⚔️ Keyword Battleground (The Gap)
#         Create a Markdown table with these columns: [Semantic Keyword | How Competitors Used It | Our Gap | Actionable Fix].

#         ## 4. 🤖 GEO & AI Visibility Strategy
#         Analyze how to win the 'AI Overview' (SGE) snippet based on competitor list usage vs our {my_data['List Count']} lists.
#         """

#         # 3. Execution
#         report = ""
#         if SDK_MODE == "NEW":
#             client = genai.Client(api_key=gemini_key)
#             for m in ['gemini-3-pro-preview', 'gemini-3-flash-preview', 'gemini-2.0-flash']:
#                 try:
#                     res = client.models.generate_content(model=m, contents=prompt)
#                     report = res.text
#                     if report: break
#                 except: continue
#         else:
#             genai.configure(api_key=gemini_key)
#             model = genai.GenerativeModel('gemini-1.5-pro')
#             report = model.generate_content(prompt).text

#         status.update(label="Analysis Complete!", state="complete")

#     # --- THE FULL DASHBOARD ---
#     st.subheader("📝 Sarayu's Strategic Action Plan")
#     st.markdown(f'<div class="strategy-box">{report}</div>', unsafe_allow_html=True)
    
#     # Word Export
#     st.download_button("📥 Download Full Word Report", create_word_report(report, keyword), file_name=f"Turacoz_Full_Audit.docx")
    
#     st.subheader("📊 Comparative Scorecard")
#     st.dataframe(pd.DataFrame(all_metrics)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count", "List Count"]], use_container_width=True)

    

#     st.subheader(f"🌍 Top Competitors Ranking for '{keyword}'")
#     grid = st.columns(2)
#     for i, c in enumerate(raw_comps[:6]):
#         with grid[i % 2]:
#             st.markdown(f"""
#             <div class="comp-card">
#                 <small style="color:#64748b;">RANK #{i+1}</small><br>
# #                 <a href="{c['link']}" target="_blank">{c['title']}</a>
# #                 <p style="font-size:0.8rem; color:#475569; margin-top:5px;">{c.get('snippet', '')}</p>
# #             </div>
# #             """, unsafe_allow_html=True)


# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# from bs4 import BeautifulSoup
# import urllib3
# import pandas as pd
# import time
# from duckduckgo_search import DDGS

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
    
#     .strategy-box table { width: 100%; border-collapse: collapse; margin: 15px 0; }
#     .strategy-box th { background-color: #f1f5f9; padding: 10px; border: 1px solid #e2e8f0; }
#     .strategy-box td { padding: 10px; border: 1px solid #e2e8f0; }
    
#     .comp-card {
#         background-color: white; padding: 12px; margin-bottom: 8px;
#         border: 1px solid #e2e8f0; border-radius: 6px; transition: transform 0.1s;
#     }
#     .comp-card:hover { transform: scale(1.01); border-color: #2563eb; }
#     a { text-decoration: none; color: #2563eb; font-weight: bold; }
    
#     .email-box {
#         background-color: #f0fdf4; padding: 20px; border: 1px solid #bbf7d0;
#         border-radius: 8px; font-family: 'Courier New', monospace; color: #166534;
#         white-space: pre-wrap;
#     }
# </style>
# """, unsafe_allow_html=True)

# # ==============================================================================
# # 2. SHARED HELPER FUNCTIONS (HYBRID & STEALTH)
# # ==============================================================================

# def search_hybrid(keyword, api_key="", cx_id=""):
#     """
#     🟢 HYBRID SEARCH: Tries Google API first. If Google fails (quota or restricted CX),
#     it silently falls back to DuckDuckGo open web search so you ALWAYS get results.
#     """
#     results = []
#     ignored = ["wikipedia.org", "amazon.com", "youtube.com", "ncbi.nlm.nih.gov", "linkedin.com", "facebook.com", "twitter.com"]

#     # ATTEMPT 1: Google Custom Search API
#     if api_key and cx_id:
#         try:
#             url = "https://www.googleapis.com/customsearch/v1"
#             headers = {'User-Agent': 'Mozilla/5.0'}
#             params = {'key': api_key, 'cx': cx_id, 'q': keyword, 'num': 10, 'gl': 'in', 'safe': 'off'}
#             response = requests.get(url, params=params, headers=headers, timeout=5)
#             data = response.json()
            
#             if 'items' in data and len(data['items']) > 0:
#                 for item in data['items']:
#                     link = item.get('link', '')
#                     if not any(bad in link for bad in ignored):
#                         results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
#                 if results:
#                     return results # Google succeeded!
#         except Exception:
#             pass # Google failed. Fall through to DDG.

#     # ATTEMPT 2: DuckDuckGo Fallback (Unrestricted Web)
#     try:
#         with DDGS() as ddgs:
#             ddg_results = list(ddgs.text(keyword, region='in-en', safesearch='off', max_results=10))
#             for item in ddg_results:
#                 link = item.get('href', '')
#                 if not any(bad in link for bad in ignored):
#                     results.append({'title': item.get('title', ''), 'url': link, 'desc': item.get('body', '')})
#         return results
#     except Exception as e:
#         return [] # Only fails if total internet loss

# def analyze_page_assets(url, keyword=""):
#     """Robust Stealth Scraper with Token Optimization & Scoring"""
#     data = {
#         "Name": "Unknown", "Role": "",
#         "SEO Score": 0, "GEO Score": 0,
#         "Word Count": 0, "H2 Count": 0, "List Count": 0, "Img Count": 0,
#         "clean_text": "", "title_tag": ""
#     }
    
#     if not url: return data

#     try:
#         # Stealth Headers to bypass firewalls
#         headers = {
#             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
#             "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
#             "Accept-Language": "en-US,en;q=0.9",
#             "Connection": "keep-alive"
#         }
        
#         response = requests.get(url, headers=headers, timeout=12, verify=False)
        
#         # Parse DOM elements for Scorecard
#         soup = BeautifulSoup(response.content, 'html.parser')
#         data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
#         data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
#         data['Img Count'] = len(soup.find_all('img'))
        
#         title = soup.find('title')
#         data['title_tag'] = title.string.strip() if title else "No Title Found"
        
#         # Try Trafilatura for clean text
#         downloaded = trafilatura.fetch_url(url)
#         text = trafilatura.extract(downloaded) if downloaded else ""
        
#         # Fallback text extraction
#         if not text:
#             for script in soup(["script", "style", "nav", "footer", "header"]):
#                 script.extract()
#             text = soup.get_text(separator=' ')
#             text = " ".join(text.split())
        
#         # Limit text to 2000 chars to save tokens for Gemini
#         data['clean_text'] = text[:2000] if text else ""
        
#         words = text.split() if text else []
#         data['Word Count'] = len(words)
        
#         # Scoring Logic
#         if len(words) > 0:
#             seo_points = min(40, (len(words)/1500 * 40)) + min(40, (data['H2 Count']*4)) + min(20, (data['Img Count']*4))
#             data['SEO Score'] = int(seo_points)
            
#             geo_points = min(50, (data['List Count']*2)) + min(30, (data['H2 Count']*3)) + min(20, (len(words)/1500*20))
#             data['GEO Score'] = int(geo_points)
            
#     except Exception:
#         pass
#     return data

# def generate_prescriptive_report(api_key, my_data, comp_blob, keyword, top_competitor_name):
#     """THE ON-PAGE AI AGENT"""
#     try:
#         genai.configure(api_key=api_key)
#         # 🟢 USING GEMINI 2.0 FLASH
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
#     st.info("System: Hybrid Search + 2026 Ready 🟢")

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
#         if not gemini_key:
#             st.error("⚠️ Please enter your Gemini API Key in the Sidebar.")
#             st.stop()

#         with st.status("🕵️ Agent is Analyzing Market Data...", expanded=True) as status:
            
#             # 1. HYBRID SEARCH
#             status.write("1️⃣ Identifying Market Leaders (Hybrid Search)...")
#             competitors = search_hybrid(keyword, google_key, google_cx)
#             final_comps = [c for c in competitors if my_url not in c['url']]
            
#             if not final_comps:
#                 status.update(label="No Competitors Found", state="error")
#                 st.error("Could not find competitors. Check connection.")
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

#         # OUTPUTS RESTORED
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
# # 5. MODULE B: OFF-PAGE OUTREACH (PHASE 2)
# # ==============================================================================
# elif app_mode == "Off-Page Outreach (Phase 2)":
#     st.title("🛡️ Phase 2: Context-Aware Outreach Agent")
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
            
#             # --- STEP 1: READ OUR CONTENT FIRST (STEALTH MODE) ---
#             status.write(f"1️⃣ Learning Turacoz Context from: {my_ref_url}...")
            
#             my_content = analyze_page_assets(my_ref_url)
            
#             if my_content and my_content['Word Count'] > 50:
#                 our_expertise = my_content['title_tag'] if my_content['title_tag'] != "No Title Found" else "Expert Medical Writing"
#                 context_text = my_content['clean_text']
#                 status.write(f"✅ Success! Read: '{our_expertise}'")
#             else:
#                 our_expertise = f"Expertise in {keyword}"
#                 context_text = f"We are a leading agency specializing in {keyword}."
#                 status.write(f"⚠️ URL Protected. Using Keyword Context: '{our_expertise}'")

#             # --- STEP 2: FIND COMPETITOR BACKLINKS (HYBRID) ---
#             status.write(f"2️⃣ Mining sites referencing **{comp_domain}**...")
            
#             query = f'"{comp_domain}" "{keyword}" -site:{comp_domain}'
#             raw_results = search_hybrid(query, google_key, google_cx)
            
#             if not raw_results:
#                 status.write("⚠️ Direct mentions restricted. Switching to 'Guest Post' search mode...")
#                 query = f'"{keyword}" guest post OR "write for us"'
#                 raw_results = search_hybrid(query, google_key, google_cx)
            
#             if not raw_results:
#                 status.update(label="No Data Found", state="error")
#                 st.error("No third-party sites found. Try a broader keyword.")
#                 st.stop()
            
#             status.write(f"✅ Found {len(raw_results)} potential targets. Analyzing relevance...")
            
#             # --- STEP 3: QUALIFY TARGETS ---
#             valid_targets = []
#             for item in raw_results[:5]: 
#                 status.write(f"   • Checking fit: {item['title'][:40]}...")
#                 content = analyze_page_assets(item['url'])
                
#                 if content and content['Word Count'] > 100:
#                     item['full_text'] = content['clean_text']
#                     valid_targets.append(item)
            
#             status.update(label=f"Analysis Complete: {len(valid_targets)} Targets Qualified", state="complete")
            
#         # --- STEP 4: GENERATE EMAILS (SARAYU) ---
#         st.subheader(f"📧 Generated Smart Pitches ({len(valid_targets)})")
        
#         try:
#             genai.configure(api_key=gemini_key)
#             model = genai.GenerativeModel('gemini-2.0-flash')
            
#             for i, target in enumerate(valid_targets):
#                 with st.expander(f"Pitch #{i+1}: {target['title']}", expanded=True):
#                     st.write(f"**Target Site:** {target['url']}")
#                     st.caption(f"**Strategy:** Leverages '{our_expertise}' to prove authority.")
                    
#                     prompt = f"""
#                     ACT AS: Sarayu, Senior SEO Lead at Turacoz.
#                     TASK: Write a "Contextual Guest Post Pitch".
                    
#                     THE SCENARIO:
#                     1. TARGET: They wrote an article "{target['title']}" ({target['url']}).
#                     2. THEIR LINK: They linked to our competitor "{comp_domain}".
#                     3. OUR EXPERTISE: We (Turacoz) have: "{our_expertise}".
#                     4. OUR CONTEXT: {context_text[:500]}
                    
#                     EMAIL GOAL:
#                     - Compliment their article.
#                     - Mention our expertise in {keyword}.
#                     - Propose a *Guest Post* that adds value.
#                     - DO NOT ask to replace the competitor link.
                    
#                     TONE: Professional, Medical/Scientific Authority.
#                     """
                    
#                     email_draft = model.generate_content(prompt).text
#                     st.markdown(f'<div class="email-box">{email_draft}</div>', unsafe_allow_html=True)
#                     time.sleep(1) # Prevent rate limits
        
#         except Exception as e:
#             st.error(f"AI Model Error: {str(e)}")



import streamlit as st
import google.generativeai as genai
import trafilatura
import requests
from bs4 import BeautifulSoup
import urllib3
import pandas as pd
import time
from duckduckgo_search import DDGS

# Disable SSL warnings for restricted corporate networks
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ==============================================================================
# 1. PAGE CONFIGURATION & CUSTOM STYLING
# ==============================================================================
st.set_page_config(
    page_title="Turacoz Strategic Intelligence",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp { background-color: #f8f9fa; }
    h1, h2, h3 { color: #0f172a; font-family: 'Helvetica Neue', sans-serif; }
    .strategy-box { 
        background-color: #ffffff; padding: 25px; border-radius: 10px; 
        border-left: 5px solid #2563eb; box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-bottom: 25px;
    }
    .comp-card {
        background-color: white; padding: 15px; margin-bottom: 12px;
        border: 1px solid #e2e8f0; border-radius: 8px; transition: 0.3s;
    }
    .comp-card:hover { border-color: #2563eb; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
    .email-box {
        background-color: #f0fdf4; padding: 20px; border: 1px solid #bbf7d0;
        border-radius: 8px; font-family: 'Courier New', monospace; color: #166534;
        white-space: pre-wrap;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. HYBRID SEARCH ENGINE (GOOGLE + DUCKDUCKGO BYPASS)
# ==============================================================================

def search_market_intelligence(keyword, api_key="", cx_id=""):
    """
    Tries Google API first. If it hits an Access Error (403), Quota limit,
    or empty results, it automatically switches to DuckDuckGo Open Search.
    """
    results = []
    ignored = ["wikipedia.org", "amazon.com", "youtube.com", "linkedin.com", "facebook.com", "twitter.com"]

    # ATTEMPT 1: Google Custom Search
    if api_key and cx_id:
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {'key': api_key, 'cx': cx_id, 'q': keyword, 'num': 10}
            resp = requests.get(url, params=params, timeout=5)
            data = resp.json()
            if 'items' in data:
                for item in data['items']:
                    link = item.get('link', '')
                    if not any(bad in link for bad in ignored):
                        results.append({'title': item.get('title'), 'url': link, 'desc': item.get('snippet', '')})
                if results: return results
        except:
            pass 

    # ATTEMPT 2: Unrestricted Open Web (DuckDuckGo)
    try:
        with DDGS() as ddgs:
            ddg_results = list(ddgs.text(keyword, region='in-en', max_results=10))
            for r in ddg_results:
                link = r.get('href', '')
                if not any(bad in link for bad in ignored):
                    results.append({'title': r.get('title', 'No Title'), 'url': link, 'desc': r.get('body', '')})
        return results
    except:
        return []

# ==============================================================================
# 3. SCRAPING & SCORING LOGIC
# ==============================================================================

def analyze_page_data(url):
    """Robust Stealth Scraper with specialized SEO/GEO metrics."""
    data = {"Name": "Unknown", "SEO Score": 0, "GEO Score": 0, "Word Count": 0, 
            "H2 Count": 0, "List Count": 0, "clean_text": "", "title_tag": ""}
    if not url: return data
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0 Safari/537.36"}
        response = requests.get(url, headers=headers, timeout=10, verify=False)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        data['title_tag'] = soup.title.string.strip() if soup.title else "Content Page"
        data['H2 Count'] = len(soup.find_all(['h1', 'h2']))
        data['List Count'] = len(soup.find_all(['ul', 'ol', 'li']))
        
        # Extract clean content using trafilatura
        text = trafilatura.extract(response.content) or soup.get_text()
        data['clean_text'] = text[:2500]
        data['Word Count'] = len(text.split())
        
        # Scoring Algorithm (Turacoz Proprietary-style)
        data['SEO Score'] = min(100, (data['Word Count']/20) + (data['H2 Count']*5))
        data['GEO Score'] = min(100, (data['List Count']*10))
    except: pass
    return data

# ==============================================================================
# 4. SIDEBAR SETTINGS
# ==============================================================================
with st.sidebar:
    st.image("https://www.turacoz.com/wp-content/uploads/2023/04/Turacoz-Logo.png", width=180)
    st.header("⚙️ Control Panel")
    app_mode = st.selectbox("Select Intelligence Module", ["On-Page Audit (Phase 1)", "Off-Page Outreach (Phase 2)"])
    st.divider()
    gemini_key = st.text_input("Gemini API Key", type="password")
    google_key = st.text_input("Google Search Key (Optional)", type="password")
    google_cx = st.text_input("Search Engine ID (Optional)")
    st.info("System: 🟢 Hybrid Bypass Active")

# ==============================================================================
# 5. MODULE: ON-PAGE AUDIT
# ==============================================================================
if app_mode == "On-Page Audit (Phase 1)":
    st.title("🛡️ On-Page Strategic Intelligence")
    st.markdown("##### Head-to-Head Competitive Content Audit")
    
    col1, col2 = st.columns(2)
    with col1: my_url = st.text_input("Turacoz Page URL", "https://www.turacoz.com/medical-writing-services-at-turacoz/")
    with col2: keyword = st.text_input("Target Ranking Keyword", "Medical Writing Services")

    if st.button("🚀 Run Comprehensive Audit", type="primary"):
        if not gemini_key:
            st.error("Please provide a Gemini API Key to run the analysis.")
        else:
            with st.status("🕵️ Gathering Intelligence...") as status:
                # 1. Competitor Discovery
                status.write("🔍 Identifying Market Leaders...")
                competitors = search_market_intelligence(keyword, google_key, google_cx)
                
                if not competitors:
                    status.update(label="Market Discovery Failed", state="error")
                    st.stop()

                # 2. Page Analysis
                status.write("📊 Analyzing Content Structures...")
                my_data = analyze_page_data(my_url)
                my_data['Role'] = "Turacoz (Us)"
                my_data['Name'] = "Turacoz"
                
                all_rows = [my_data]
                for i, c in enumerate(competitors[:3]):
                    c_data = analyze_page_data(c['url'])
                    c_data['Role'] = "Competitor"
                    c_data['Name'] = c['title'][:25]
                    all_rows.append(c_data)

                # 3. AI Generation
                status.write("🤖 Sarayu Agent generating Strategic Report...")
                genai.configure(api_key=gemini_key)
                model = genai.GenerativeModel('gemini-2.0-flash')
                
                comp_context = competitors[0].get('desc', '')
                prompt = f"""
                ACT AS: Senior SEO Strategist. 
                KEYWORD: {keyword}. 
                OUR CONTENT: {my_data['clean_text'][:1500]}. 
                TOP COMPETITOR: {comp_context}. 
                TASK: Provide a detailed gap analysis in Markdown. Give exact changes for H1 and Body to win in 2026.
                """
                report = model.generate_content(prompt).text
                status.update(label="Intelligence Gathered!", state="complete")

            # OUTPUTS
            st.subheader("📝 Strategic Action Plan")
            st.markdown(f'<div class="strategy-box">{report}</div>', unsafe_allow_html=True)
            
            st.subheader("📊 Competitive Scorecard")
            st.dataframe(pd.DataFrame(all_rows)[["Name", "Role", "SEO Score", "GEO Score", "Word Count", "H2 Count"]], use_container_width=True)

            st.subheader(f"🌍 Live Ranking Leaders for '{keyword}'")
            for i, c in enumerate(competitors[:5]):
                st.markdown(f"""
                <div class="comp-card">
                    <b>RANK #{i+1}</b> | <a href="{c['url']}" target="_blank">{c['title']}</a><br>
                    <small style="color: #64748b;">{c['desc']}</small>
                </div>
                """, unsafe_allow_html=True)

# ==============================================================================
# 6. MODULE: OFF-PAGE OUTREACH
# ==============================================================================
elif app_mode == "Off-Page Outreach (Phase 2)":
    st.title("📧 Context-Aware Outreach Agent")
    st.info("Strategy: Identify sites mentioning competitors and generate guest post pitches.")

    c1, c2 = st.columns(2)
    with c1: target_keyword = st.text_input("Industry Topic", "Medical Writing")
    with c2: comp_domain = st.text_input("Competitor Domain", "propharmagroup.com")
    
    if st.button("🔍 Mine Prospects & Pitch"):
        if not gemini_key:
            st.error("Gemini Key required.")
        else:
            with st.status("⛏️ Mining industry mentions...") as status:
                query = f'"{comp_domain}" {target_keyword} -site:{comp_domain}'
                prospects = search_market_intelligence(query, google_key, google_cx)
                
                if not prospects:
                    status.update(label="No prospects found. Try a broader topic.", state="error")
                    st.stop()
                
                status.update(label=f"Found {len(prospects)} high-value prospects!", state="complete")
            
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-2.0-flash')
            
            for i, p in enumerate(prospects[:3]):
                with st.expander(f"Prospect: {p['title']}"):
                    st.write(f"**URL:** {p['url']}")
                    email_prompt = f"Write a professional, collaborative guest post pitch for Turacoz to the editor of {p['url']}. Topic: {target_keyword}."
                    email = model.generate_content(email_prompt).text
                    st.markdown(f'<div class="email-box">{email}</div>', unsafe_allow_html=True)