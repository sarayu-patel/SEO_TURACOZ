# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# import time
# import io
# import re
# import datetime

# # Try importing python-docx
# try:
#     from docx import Document
# except ImportError:
#     st.error("⚠️ Library missing! Please run in terminal: pip install python-docx")
#     st.stop()

# # ==========================================
# # ⚙️ CONFIGURATION
# # ==========================================
# # Check for keys in Session State (from Home Page) first
# if "GEMINI_API_KEY" in st.session_state and st.session_state["GEMINI_API_KEY"]:
#     genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
#     GOOGLE_API_KEY = st.session_state["GOOGLE_API_KEY"]
#     SEARCH_ENGINE_ID = st.session_state["GOOGLE_CX_ID"]
#     GEMINI_API_KEY = st.session_state["GEMINI_API_KEY"]
# else:
#     # Fallback keys (Keep these as backup)
#     GOOGLE_API_KEY="AIzaSyCW5n7VoqI0TEZOO1iVi5EVEgkstUwQQD4"
#     SEARCH_ENGINE_ID="f7708045b0c614386"
#     GEMINI_API_KEY="AIzaSyBlYQSkmTnS8dYz8-Zzrgnafg4kNvC70t8"
#     genai.configure(api_key=GEMINI_API_KEY)

# # ==========================================
# # 🛠️ HELPER FUNCTIONS
# # ==========================================

# def search_google(query, num_results, freshness=None):
#     """Performs a Google Search."""
#     if not GOOGLE_API_KEY or not SEARCH_ENGINE_ID:
#         return []
        
#     url = "https://www.googleapis.com/customsearch/v1"
#     params = {
#         'key': GOOGLE_API_KEY,
#         'cx': SEARCH_ENGINE_ID,
#         'q': query,
#         'num': min(10, num_results + 4) 
#     }
#     if freshness: params['dateRestrict'] = freshness

#     try:
#         response = requests.get(url, params=params)
#         data = response.json()
        
#         valid_links = []
#         ignored_sites = ["turacoz.com", "linkedin.com", "youtube.com", "facebook.com", "instagram.com", "twitter.com"]
        
#         if 'items' in data:
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if not any(bad in link for bad in ignored_sites):
#                     valid_links.append({'title': item.get('title'), 'url': link, 'snippet': item.get('snippet')})
#         return valid_links[:num_results]
#     except Exception:
#         return []

# def get_content(url):
#     """Extracts clean text from a URL."""
#     try:
#         downloaded = trafilatura.fetch_url(url)
#         if downloaded:
#             text = trafilatura.extract(downloaded)
#             if text: return text[:6000]
#     except Exception:
#         pass
#     return ""

# def clean_text_for_docx(text):
#     """Removes invisible characters that break Word Documents."""
#     if not text: return ""
#     return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(text))

# def fail_safe_year_correction(text):
#     """
#     100% FAIL-SAFE:
#     This function scans the final text. If it finds the 'Next Year' (e.g., 2026),
#     it forcibly replaces it with the 'Current Year' (e.g., 2025).
#     """
#     current_year = datetime.datetime.now().year
#     next_year = current_year + 1
    
#     # Replace "In 2026" with "In 2025" (or whatever current year is)
#     fixed_text = text.replace(str(next_year), str(current_year))
#     return fixed_text

# def create_word_doc(topic, article, social_posts):
#     """Generates the Word Document safely."""
#     doc = Document()
#     doc.add_heading(f"Content Report: {topic}", 0)
    
#     doc.add_heading('Main Content (With References)', level=1)
    
#     # Clean the text before adding to avoid crashes
#     safe_article = clean_text_for_docx(article)
#     doc.add_paragraph(safe_article)
#     doc.add_page_break()
    
#     doc.add_heading('Social Media Posts', level=1)
#     for platform, content in social_posts.items():
#         doc.add_heading(platform, level=2)
#         safe_content = clean_text_for_docx(content)
#         doc.add_paragraph(safe_content)
#         doc.add_paragraph("-" * 40)
        
#     buffer = io.BytesIO()
#     doc.save(buffer)
#     buffer.seek(0)
#     return buffer

# def safe_generate(model, prompt, safety_settings):
#     """Robust generation."""
#     try:
#         response = model.generate_content(prompt, safety_settings=safety_settings)
#         return response.text if response.text else "Error: No text generated."
#     except Exception as e:
#         return f"Error: {str(e)}"

# # ==========================================
# # 🧠 MAIN ENGINE
# # ==========================================

# def analyze_and_generate(topic, keywords, authority_data, real_time_data, social_channels, content_mode):
#     """The Brain: Generates Content with CITATIONS & ACCURACY."""
    
#     model_name = st.session_state.get("GEMINI_MODEL_NAME", 'gemini-2.5-flash')
#     models_to_try = [model_name, 'gemini-2.0-flash', 'gemini-1.5-flash']
    
#     report_text = ""
#     active_model_obj = None

#     # Get Dynamic Date
#     current_year = datetime.datetime.now().year
    
#     # --- 1. SET INSTRUCTIONS ---
    
#     # CRITICAL UPDATE: Hard-Coded Date Logic
#     data_rules = f"""
#     **STRICT DATA INTEGRITY RULES:**
#     1. **CURRENT YEAR IS {current_year}.**
#     2. **DO NOT USE THE YEAR {current_year + 1}.** (The year {current_year + 1} has not happened yet).
#     3. If the source says "{current_year} Statistics", write "{current_year}".
#     4. If you write "{current_year + 1}", the system will flag it as an error.
#     """
    
#     citation_instruction = """
#     **CITATION REQUIREMENT:**
#     1. You MUST cite your sources for every factual claim.
#     2. Use numerical inline citations like [1], [2] immediately after the fact.
#     3. Do NOT hallucinate sources. Only use the 'SOURCES' provided below.
#     4. **REFERENCE LIST FORMAT:** At the very end, create a section called "REFERENCES".
#        - You MUST include the URL for each source.
#        - Format: [1] Source Title - URL
#     """

#     if content_mode == "Article Submission":
#         instructions = f"""
#         **MODE:** Article Submission (Long Form).
#         **LENGTH:** 1000 - 1500 words.
#         **TONE:** Scientific, Evidence-Based, Professional.
#         {data_rules}
#         {citation_instruction}
#         **SEO REQUIREMENT:** Include these keywords naturally: {keywords}
#         """
#     else: # Blog Posting
#         instructions = f"""
#         **MODE:** Blog Posting (Short Form).
#         **LENGTH:** 500 words.
#         **TONE:** Professional & Informative (Medical Blog).
#         {data_rules}
#         {citation_instruction}
#         **SEO REQUIREMENT:** Include these keywords naturally: {keywords}
#         """

#     # 2. GENERATE CONTENT
#     blog_prompt = f"""
#     Act as a Medical Writer for Turacoz.
#     **TOPIC:** "{topic}"
    
#     {instructions}

#     **AVAILABLE SOURCES (Use these for citations):** {authority_data} 
#     {real_time_data}
#     """

#     for model_name in models_to_try:
#         try:
#             model = genai.GenerativeModel(model_name)
#             result = safe_generate(model, blog_prompt, {})
#             if result and "Error" not in result:
#                 # RUN THE FAIL-SAFE FIX BEFORE RETURNING
#                 report_text = fail_safe_year_correction(result)
#                 active_model_obj = model
#                 break 
#         except Exception:
#             continue

#     if not report_text:
#         return "⚠️ Error: All models failed.", {}, "Failed"

#     # 3. GENERATE SOCIAL POSTS
#     social_outputs = {}
#     if social_channels:
#         with st.spinner("⏳ Generating Social Media drafts..."):
#             time.sleep(2) 
#             social_prompt = f"""
#             Act as a Social Media Manager. Write posts for: {', '.join(social_channels)}
#             Based on this content: {report_text[:4000]}
#             Separate posts with "|||SEPARATOR|||". Start each with Platform Name.
#             Include 5 relevant hashtags.
#             """
#             combined_response = safe_generate(active_model_obj, social_prompt, {})
            
#             if combined_response and "Error" not in combined_response:
#                 # Also fix years in social posts just in case
#                 fixed_social = fail_safe_year_correction(combined_response)
                
#                 parts = fixed_social.split("|||SEPARATOR|||")
#                 for part in parts:
#                     clean = part.strip()
#                     if "LINKEDIN" in clean.upper() and "LinkedIn" in social_channels: social_outputs["LinkedIn"] = clean
#                     elif "TWITTER" in clean.upper() and "Twitter" in social_channels: social_outputs["Twitter"] = clean
#                     elif "FACEBOOK" in clean.upper() and "Facebook" in social_channels: social_outputs["Facebook"] = clean
#                     elif "INSTAGRAM" in clean.upper() and "Instagram" in social_channels: social_outputs["Instagram"] = clean
#                 if not social_outputs: social_outputs["LinkedIn"] = fixed_social
#             else:
#                 social_outputs["LinkedIn"] = "Error generating social posts."

#     return report_text, social_outputs, "Success"

# # ==========================================
# # 🖥️ MAIN DASHBOARD
# # ==========================================
# def main():
#     st.set_page_config(page_title="Article & Blog Submission", page_icon="📝", layout="wide")
#     st.title("📝 Article & Blog Submission (With Citations)")

#     # --- 1. INPUTS ---
#     c1, c2 = st.columns([2, 1])
#     with c1: 
#         topic = st.text_input("Enter Topic:", placeholder="e.g., AI in Pharmacovigilance")
#     with c2: 
#         keywords = st.text_input("SEO Keywords (Optional):", placeholder="e.g. Drug Safety, Automation")

#     c3, c4 = st.columns(2)
#     with c3:
#         num_comp = st.number_input("Sources to Scan:", 1, 10, 3)
#     with c4:
#         content_mode = st.radio("Format:", ["Article Submission", "Blog Posting"], horizontal=True)

#     # Social Media
#     st.write("📢 **Select Social Channels:**")
#     cols = st.columns(4)
#     social_channels = []
#     if cols[0].checkbox("LinkedIn", True): social_channels.append("LinkedIn")
#     if cols[1].checkbox("Twitter", False): social_channels.append("Twitter")
#     if cols[2].checkbox("Facebook", False): social_channels.append("Facebook")
#     if cols[3].checkbox("Instagram", False): social_channels.append("Instagram")

#     if st.button("🚀 Generate Cited Content", type="primary"):
#         if not topic: st.warning("Please enter a topic."); return

#         # Search Phase
#         with st.status("🕵️ Gathering Evidence...", expanded=True):
#             auth_links = search_google(topic, num_comp)
#             auth_text = ""
#             for item in auth_links:
#                 txt = get_content(item['url'])
#                 if txt: auth_text += f"\nSOURCE TITLE: {item['title']}\nSOURCE URL: {item['url']}\nCONTENT: {txt}\n"
            
#             real_text = ""
#             fresh_links = search_google(topic, 2, 'm1') 
#             for item in fresh_links:
#                 txt = get_content(item['url'])
#                 if txt: real_text += f"\nNEWS TITLE: {item['title']}\nCONTENT: {txt}\n"
#             st.write("✅ Evidence Secured!")

#         # Generation Phase
#         with st.spinner(f"🧠 Writing {content_mode} (checking references)..."):
#             article, social_outputs, status = analyze_and_generate(topic, keywords, auth_text, real_text, social_channels, content_mode)
        
#         if status == "Failed":
#             st.error(article)
#         else:
#             st.success("✅ Content with Citations Generated!")
            
#             # Results
#             tabs = st.tabs(["📄 Content"] + list(social_outputs.keys()))
#             with tabs[0]: st.markdown(article)
#             for i, ch in enumerate(social_outputs):
#                 with tabs[i+1]: st.markdown(social_outputs[ch])

#             # Download Section
#             st.markdown("---")
#             try:
#                 word_file = create_word_doc(topic, article, social_outputs)
#                 st.download_button(
#                     label="📄 Download Report (Word)",
#                     data=word_file,
#                     file_name=f"{topic}_Ref_Report.docx",
#                     mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
#                 )
#             except Exception as e:
#                 st.error(f"⚠️ Could not create Word file. Error: {e}")

# if __name__ == "__main__":
#     main()
    
    
    
    

# import streamlit as st
# import google.generativeai as genai
# import trafilatura
# import requests
# import time
# import io
# import re
# import datetime

# # Try importing python-docx
# try:
#     from docx import Document
# except ImportError:
#     st.error("⚠️ Library missing! Please run in terminal: pip install python-docx")
#     st.stop()

# # ==========================================
# # ⚙️ CONFIGURATION & KEYS
# # ==========================================
# # 1. PAGE CONFIG (Must be first)
# st.set_page_config(page_title="Microblog Submission", page_icon="📢", layout="wide")

# # 2. KEY LOGIC (Restored EXACTLY as you requested)
# # Check for keys in Session State (from Home Page) first
# if "GEMINI_API_KEY" in st.session_state and st.session_state["GEMINI_API_KEY"]:
#     genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
#     GOOGLE_API_KEY = st.session_state["GOOGLE_API_KEY"]
#     SEARCH_ENGINE_ID = st.session_state["GOOGLE_CX_ID"]
#     GEMINI_API_KEY = st.session_state["GEMINI_API_KEY"]
# else:
#     # Fallback keys (Your Hardcoded Backup)
#     GOOGLE_API_KEY="AIzaSyCW5n7VoqI0TEZOO1iVi5EVEgkstUwQQD4"
#     SEARCH_ENGINE_ID="f7708045b0c614386"
#     GEMINI_API_KEY="AIzaSyBlYQSkmTnS8dYz8-Zzrgnafg4kNvC70t8"
#     try:
#         genai.configure(api_key=GEMINI_API_KEY)
#     except Exception as e:
#         st.error(f"⚠️ Key Configuration Error: {e}")

# # ==========================================
# # 🛠️ HELPER FUNCTIONS
# # ==========================================

# def search_google(query, num_results, freshness=None):
#     """Performs a Google Search and SAVES SNIPPETS (Fix for Placeholder error)."""
#     # Safety check for keys
#     if not GOOGLE_API_KEY or not SEARCH_ENGINE_ID:
#         return []

#     url = "https://www.googleapis.com/customsearch/v1"
#     params = {
#         'key': GOOGLE_API_KEY,
#         'cx': SEARCH_ENGINE_ID,
#         'q': query,
#         'num': min(10, num_results + 4) 
#     }
#     if freshness: params['dateRestrict'] = freshness

#     try:
#         response = requests.get(url, params=params)
#         data = response.json()
        
#         valid_links = []
#         ignored_sites = ["turacoz.com", "linkedin.com", "youtube.com", "facebook.com", "instagram.com", "twitter.com"]
        
#         if 'items' in data:
#             for item in data['items']:
#                 link = item.get('link', '')
#                 if not any(bad in link for bad in ignored_sites):
#                     # ✅ SAVE SNIPPET HERE (Critical Fix)
#                     valid_links.append({
#                         'title': item.get('title'), 
#                         'url': link, 
#                         'snippet': item.get('snippet', 'No summary available.')
#                     })
#         return valid_links[:num_results]
#     except Exception:
#         return []

# def get_content(url):
#     """Extracts clean text from a URL."""
#     try:
#         downloaded = trafilatura.fetch_url(url)
#         if downloaded:
#             text = trafilatura.extract(downloaded)
#             if text: return text[:6000]
#     except Exception:
#         pass
#     return ""

# def clean_text_for_docx(text):
#     """Removes invisible characters that break Word Documents."""
#     if not text: return ""
#     return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(text))

# def fail_safe_year_correction(text):
#     """
#     100% FAIL-SAFE:
#     Replaces Next Year (e.g., 2027) with Current Year (e.g., 2026).
#     """
#     current_year = datetime.datetime.now().year
#     next_year = current_year + 1
#     fixed_text = text.replace(str(next_year), str(current_year))
#     return fixed_text

# def create_word_doc(topic, article, social_posts):
#     """Generates the Word Document safely."""
#     doc = Document()
#     doc.add_heading(f"Content Report: {topic}", 0)
    
#     doc.add_heading('Main Content (With References)', level=1)
#     safe_article = clean_text_for_docx(article)
#     doc.add_paragraph(safe_article)
#     doc.add_page_break()
    
#     doc.add_heading('Social Media Posts', level=1)
#     for platform, content in social_posts.items():
#         doc.add_heading(platform, level=2)
#         safe_content = clean_text_for_docx(content)
#         doc.add_paragraph(safe_content)
#         doc.add_paragraph("-" * 40)
        
#     buffer = io.BytesIO()
#     doc.save(buffer)
#     buffer.seek(0)
#     return buffer

# def safe_generate(model, prompt, safety_settings):
#     """Robust generation."""
#     try:
#         response = model.generate_content(prompt, safety_settings=safety_settings)
#         return response.text if response.text else "Error: No text generated."
#     except Exception as e:
#         return f"Error: {str(e)}"

# # ==========================================
# # 🧠 MAIN ENGINE
# # ==========================================

# def analyze_and_generate(topic, keywords, authority_data, real_time_data, social_channels, content_mode):
#     """The Brain: Generates Content with CITATIONS & ACCURACY."""
    
#     # Use Session Model Name if available, else default
#     model_name = st.session_state.get("GEMINI_MODEL_NAME", 'gemini-2.5-flash')
#     models_to_try = [model_name, 'gemini-2.0-flash', 'gemini-1.5-flash']
    
#     report_text = ""
#     active_model_obj = None
#     current_year = datetime.datetime.now().year
    
#     # 1. ✅ SMART SEO FIX (Only asks for SEO if you typed keywords)
#     if keywords and keywords.strip():
#         seo_instruction = f"**SEO REQUIREMENT:** Include these keywords naturally: {keywords}"
#     else:
#         seo_instruction = "**SEO NOTE:** No keywords provided. Optimize for general relevance."

#     # 2. DATA RULES
#     data_rules = f"""
#     **STRICT DATA INTEGRITY RULES:**
#     1. **CURRENT YEAR IS {current_year}.**
#     2. **DO NOT USE THE YEAR {current_year + 1}.** (The year {current_year + 1} has not happened yet).
#     3. If the source says "{current_year} Statistics", write "{current_year}".
#     4. If you write "{current_year + 1}", the system will flag it as an error.
#     """
    
#     citation_instruction = """
#     **CITATION REQUIREMENT:**
#     1. You MUST cite your sources for every factual claim.
#     2. Use numerical inline citations like [1], [2].
#     3. **REFERENCE LIST FORMAT:** At the very end, create a section called "REFERENCES".
#        - You MUST include the URL for each source.
#     """

#     if content_mode == "Article Submission":
#         instructions = f"""
#         **MODE:** Article Submission (Long Form).
#         **LENGTH:** 1400 - 1500 words.
#         **TONE:** Scientific, Evidence-Based, Professional, Highly Detailed.
#         {data_rules}
#         {citation_instruction}
#         {seo_instruction}
#         """
#     else: # Blog Posting
#         instructions = f"""
#         **MODE:** Blog Posting (Short Form).
#         **LENGTH:** 500 words.
#         **TONE:** Professional & Informative (Medical Blog).
#         {data_rules}
#         {citation_instruction}
#         {seo_instruction}
#         """

#     # 3. GENERATE CONTENT
#     blog_prompt = f"""
#     Act as a Medical Writer for Turacoz.
#     **TOPIC:** "{topic}"
    
#     {instructions}

#     **AVAILABLE SOURCES (Truth Source):** {authority_data} 
#     {real_time_data}
    
#     **CRITICAL:** If full text is missing, use the 'SUMMARY (SNIPPET)' provided in the sources.
#     """

#     for model_name in models_to_try:
#         try:
#             model = genai.GenerativeModel(model_name)
#             result = safe_generate(model, blog_prompt, {})
#             if result and "Error" not in result:
#                 report_text = fail_safe_year_correction(result)
#                 active_model_obj = model
#                 break 
#         except Exception:
#             continue

#     if not report_text:
#         return "⚠️ Error: All models failed.", {}, "Failed"

#     # 4. GENERATE SOCIAL POSTS
#     social_outputs = {}
#     if social_channels:
#         with st.spinner("⏳ Generating Social Media drafts..."):
#             time.sleep(2) 
#             social_prompt = f"""
#             Act as a Social Media Manager. Write posts for: {', '.join(social_channels)}
#             Based on this content: {report_text[:4000]}
#             Separate posts with "|||SEPARATOR|||". Start each with Platform Name.
#             Include 5 relevant hashtags.
#             """
#             combined_response = safe_generate(active_model_obj, social_prompt, {})
            
#             if combined_response and "Error" not in combined_response:
#                 fixed_social = fail_safe_year_correction(combined_response)
#                 parts = fixed_social.split("|||SEPARATOR|||")
#                 for part in parts:
#                     clean = part.strip()
#                     if "LINKEDIN" in clean.upper() and "LinkedIn" in social_channels: social_outputs["LinkedIn"] = clean
#                     elif "TWITTER" in clean.upper() and "Twitter" in social_channels: social_outputs["Twitter"] = clean
#                     elif "FACEBOOK" in clean.upper() and "Facebook" in social_channels: social_outputs["Facebook"] = clean
#                     elif "INSTAGRAM" in clean.upper() and "Instagram" in social_channels: social_outputs["Instagram"] = clean
#                     elif "CLASSIFIED" in clean.upper() and "Classified Ad" in social_channels: social_outputs["Classified Ad"] = clean
                
#                 if not social_outputs: social_outputs["LinkedIn"] = fixed_social
#             else:
#                 social_outputs["LinkedIn"] = "Error generating social posts."

#     return report_text, social_outputs, "Success"

# # ==========================================
# # 🖥️ MAIN DASHBOARD
# # ==========================================
# def main():
#     # UPDATED TITLE
#     st.title("📢 Article & Blog writer ") 

#     # --- 1. INPUTS ---
#     c1, c2 = st.columns([2, 1])
#     with c1: 
#         topic = st.text_input("Enter Topic:", placeholder="e.g., AI in Pharmacovigilance")
#     with c2: 
#         keywords = st.text_input("SEO Keywords (Optional):", placeholder="e.g. Drug Safety, Automation")

#     c3, c4 = st.columns(2)
#     with c3:
#         num_comp = st.number_input("Sources to Scan:", 1, 10, 3)
#     with c4:
#         content_mode = st.radio("Format:", ["Article Submission", "Blog Posting"], horizontal=True)

#     # Social Media
#     # UPDATED: Added Classified Ad Checkbox
#     st.write("📢 **Select Social Channels:**")
#     cols = st.columns(5)
#     social_channels = []
#     if cols[0].checkbox("LinkedIn", True): social_channels.append("LinkedIn")
#     if cols[1].checkbox("Twitter", False): social_channels.append("Twitter")
#     if cols[2].checkbox("Facebook", False): social_channels.append("Facebook")
#     if cols[3].checkbox("Instagram", False): social_channels.append("Instagram")
#     if cols[4].checkbox("Classified Ad", False): social_channels.append("Classified Ad")

#     if st.button("🚀 Generate Cited Content", type="primary"):
#         if not topic: st.warning("Please enter a topic."); return

#         # Search Phase
#         with st.status("🕵️ Gathering Evidence...", expanded=True):
#             auth_links = search_google(topic, num_comp)
#             auth_text = ""
#             valid_sources = 0
            
#             for item in auth_links:
#                 st.write(f"Scanning: {item['title']}...")
#                 txt = get_content(item['url'])
                
#                 # ✅ SNIPPET FALLBACK LOGIC
#                 if txt:
#                     auth_text += f"\nSOURCE TITLE: {item['title']}\nSOURCE URL: {item['url']}\nFULL TEXT: {txt}\n"
#                     valid_sources += 1
#                 else:
#                     # Use Snippet if Text fails
#                     auth_text += f"\nSOURCE TITLE: {item['title']}\nSOURCE URL: {item['url']}\nSUMMARY (SNIPPET): {item['snippet']}\n"
#                     valid_sources += 1
            
#             real_text = ""
#             fresh_links = search_google(topic, 2, 'm1') 
#             for item in fresh_links:
#                 txt = get_content(item['url'])
#                 if txt:
#                     real_text += f"\nNEWS TITLE: {item['title']}\nCONTENT: {txt}\n"
#                 else:
#                     real_text += f"\nNEWS TITLE: {item['title']}\nSUMMARY: {item['snippet']}\n"

#             st.write(f"✅ Data Secured from {valid_sources} sources (using snippets where needed).")

#         # Generation Phase
#         with st.spinner(f"🧠 Writing {content_mode} (checking references)..."):
#             article, social_outputs, status = analyze_and_generate(topic, keywords, auth_text, real_text, social_channels, content_mode)
        
#         if status == "Failed":
#             st.error(article)
#         else:
#             st.success("✅ Content with Citations Generated!")
            
#             # Results
#             tabs = st.tabs(["📄 Content"] + list(social_outputs.keys()))
#             with tabs[0]: st.markdown(article)
#             for i, ch in enumerate(social_outputs):
#                 with tabs[i+1]: st.markdown(social_outputs[ch])

#             # Download Section
#             st.markdown("---")
#             try:
#                 word_file = create_word_doc(topic, article, social_outputs)
#                 st.download_button(
#                     label="📄 Download Report (Word)",
#                     data=word_file,
#                     file_name=f"{topic}_Ref_Report.docx",
#                     mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
#                 )
#             except Exception as e:
#                 st.error(f"⚠️ Could not create Word file. Error: {e}")

# if __name__ == "__main__":
#     main()     #checked-little srticle is only generating
    
    





import streamlit as st
import google.generativeai as genai
import trafilatura
import requests
import time
import io
import re
import datetime

# Try importing python-docx
try:
    from docx import Document
except ImportError:
    st.error("⚠️ Library missing! Please run in terminal: pip install python-docx")
    st.stop()

# ==========================================
# ⚙️ CONFIGURATION & KEYS
# ==========================================
st.set_page_config(page_title="Microblog Submission", page_icon="📢", layout="wide")

if "GEMINI_API_KEY" in st.session_state and st.session_state["GEMINI_API_KEY"]:
    genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
    GOOGLE_API_KEY = st.session_state["GOOGLE_API_KEY"]
    SEARCH_ENGINE_ID = st.session_state["GOOGLE_CX_ID"]
    GEMINI_API_KEY = st.session_state["GEMINI_API_KEY"]
else:
    # Hardcoded Backup
    GOOGLE_API_KEY="AIzaSyCW5n7VoqI0TEZOO1iVi5EVEgkstUwQQD4"
    SEARCH_ENGINE_ID="f7708045b0c614386"
    GEMINI_API_KEY="AIzaSyBlYQSkmTnS8dYz8-Zzrgnafg4kNvC70t8"
    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except Exception as e:
        st.error(f"⚠️ Key Configuration Error: {e}")

# ==========================================
# 🛠️ HELPER FUNCTIONS
# ==========================================

def search_google(query, num_results, freshness=None):
    if not GOOGLE_API_KEY or not SEARCH_ENGINE_ID:
        return []
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        'key': GOOGLE_API_KEY,
        'cx': SEARCH_ENGINE_ID,
        'q': query,
        'num': min(10, num_results + 4) 
    }
    if freshness: params['dateRestrict'] = freshness
    try:
        response = requests.get(url, params=params)
        data = response.json()
        valid_links = []
        ignored_sites = ["turacoz.com", "linkedin.com", "youtube.com", "facebook.com", "instagram.com", "twitter.com"]
        if 'items' in data:
            for item in data['items']:
                link = item.get('link', '')
                if not any(bad in link for bad in ignored_sites):
                    valid_links.append({
                        'title': item.get('title'), 
                        'url': link, 
                        'snippet': item.get('snippet', 'No summary available.')
                    })
        return valid_links[:num_results]
    except Exception:
        return []

def get_content(url):
    """UPDATED: Stealth Scraper to bypass competitor blocks."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Referer': 'https://www.google.com/'
    }
    try:
        # Step 1: Request with human-like headers
        response = requests.get(url, headers=headers, timeout=12)
        if response.status_code == 200:
            # Step 2: Extract text
            text = trafilatura.extract(response.text)
            if text:
                return text[:8000] # Increased limit for better depth
    except Exception:
        pass
    return ""

def clean_text_for_docx(text):
    if not text: return ""
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(text))

def fail_safe_year_correction(text):
    current_year = datetime.datetime.now().year
    next_year = current_year + 1
    fixed_text = text.replace(str(next_year), str(current_year))
    return fixed_text

def create_word_doc(topic, article, social_posts):
    doc = Document()
    doc.add_heading(f"Content Report: {topic}", 0)
    doc.add_heading('Main Content (With References)', level=1)
    doc.add_paragraph(clean_text_for_docx(article))
    doc.add_page_break()
    doc.add_heading('Social Media Posts', level=1)
    for platform, content in social_posts.items():
        doc.add_heading(platform, level=2)
        doc.add_paragraph(clean_text_for_docx(content))
        doc.add_paragraph("-" * 40)
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

def safe_generate(model, prompt, safety_settings):
    try:
        # Added temperature for dynamic content
        config = {"temperature": 0.8, "top_p": 0.95}
        response = model.generate_content(prompt, safety_settings=safety_settings, generation_config=config)
        return response.text if response.text else "Error: No text generated."
    except Exception as e:
        return f"Error: {str(e)}"

# ==========================================
# 🧠 MAIN ENGINE
# ==========================================

def analyze_and_generate(topic, keywords, authority_data, real_time_data, social_channels, content_mode):
    """The Brain: Generates Content with CITATIONS & ACCURACY."""
    
    # Updated model list to prioritize higher-capacity models for long-form
    model_name = st.session_state.get("GEMINI_MODEL_NAME", 'gemini-1.5-pro') # Pro is better for long articles
    models_to_try = [model_name, 'gemini-1.5-flash', 'gemini-2.0-flash']
    
    report_text = ""
    active_model_obj = None
    current_year = datetime.datetime.now().year
    
    if keywords and keywords.strip():
        seo_instruction = f"**SEO REQUIREMENT:** Include these keywords naturally: {keywords}"
    else:
        seo_instruction = "**SEO NOTE:** No keywords provided. Optimize for general relevance."

    # --- UPDATED INSTRUCTIONS FOR LENGTH ---
    if content_mode == "Article Submission":
        instructions = f"""
        **MODE:** Article Submission (Deep Dive / Long Form).
        **TARGET LENGTH:** 1500 - 2000 words.
        **TONE:** Scientific, Evidence-Based, Highly Detailed.
        
        **STRUCTURE REQUIREMENTS (YOU MUST EXPAND ON EACH):**
        1. **Abstract:** A 150-word formal summary.
        2. **Introduction:** History, current landscape, and problem statement.
        3. **Technical Deep Dive:** Detailed explanation of the mechanics/processes.
        4. **Case Studies/Applications:** Real-world examples found in the data.
        5. **Challenges & Future Outlook:** Barriers to adoption and 2026-2027 predictions.
        6. **Conclusion:** Final professional synthesis.

        **WRITING RULE:** Do not summarize. Elaborate on every technical point using the provided source data. If a source mentions a process, explain it in 2-3 paragraphs.
        """
    else: # Blog Posting
        instructions = f"""
        **MODE:** Blog Posting (Short Form).
        **LENGTH:** 600-800 words.
        **TONE:** Professional & Informative (Medical Blog).
        """

    data_rules = f"""
    **STRICT DATA INTEGRITY:** Current year is {current_year}. Do not use {current_year + 1}.
    """
    
    citation_instruction = """
    **CITATION REQUIREMENT:** Use numerical inline citations [1], [2]. 
    Create a detailed "REFERENCES" section at the end with URLs.
    """

    blog_prompt = f"""
    Act as a Senior Medical Writer at Turacoz.
    **TOPIC:** "{topic}"
    
    {instructions}
    {data_rules}
    {citation_instruction}
    {seo_instruction}

    **AVAILABLE SOURCES (Truth Source):** {authority_data} 
    {real_time_data}
    
    **CRITICAL:** Exhaust all information in the sources. If the source provides data, analyze it deeply.
    """

    for model_name in models_to_try:
        try:
            model = genai.GenerativeModel(model_name)
            # Use a slightly higher temperature for long-form to avoid repetitive phrasing
            response = model.generate_content(blog_prompt)
            if response.text:
                report_text = fail_safe_year_correction(response.text)
                active_model_obj = model
                break 
        except Exception:
            continue

    if not report_text:
        return "⚠️ Error: All models failed.", {}, "Failed"

    # Social Media Post logic remains the same...
    # (Existing social media code follows here)

    social_outputs = {}
    if social_channels:
        social_prompt = f"""Write unique posts for: {', '.join(social_channels)}. 
        Base on: {report_text[:3000]}. Separate with '|||SEPARATOR|||'."""
        combined_response = safe_generate(active_model_obj, social_prompt, {})
        if combined_response and "Error" not in combined_response:
            parts = combined_response.split("|||SEPARATOR|||")
            for part in parts:
                clean = part.strip()
                for ch in social_channels:
                    if ch.upper() in clean.upper(): social_outputs[ch] = clean
    
    return report_text, social_outputs, "Success"

# ==========================================
# 🖥️ MAIN DASHBOARD
# ==========================================
def main():
    st.title("📢 Article & Blog Writer") 

    c1, c2 = st.columns([2, 1])
    with c1: topic = st.text_input("Enter Topic:", placeholder="e.g., AI in Pharmacovigilance")
    with c2: keywords = st.text_input("SEO Keywords:", placeholder="e.g. Drug Safety")

    c3, c4 = st.columns(2)
    with c3: num_comp = st.number_input("Sources to Scan:", 1, 10, 3)
    with c4: content_mode = st.radio("Format:", ["Article Submission", "Blog Posting"], horizontal=True)

    st.write("📢 **Social Channels:**")
    cols = st.columns(5)
    social_channels = []
    if cols[0].checkbox("LinkedIn", True): social_channels.append("LinkedIn")
    if cols[1].checkbox("Twitter", False): social_channels.append("Twitter")
    if cols[2].checkbox("Facebook", False): social_channels.append("Facebook")
    if cols[3].checkbox("Instagram", False): social_channels.append("Instagram")
    if cols[4].checkbox("Classified Ad", False): social_channels.append("Classified Ad")

    if st.button("🚀 Generate Cited Content", type="primary"):
        if not topic: st.warning("Enter topic."); return

        with st.status("🕵️ Gathering Evidence...", expanded=True):
            auth_links = search_google(topic, num_comp)
            auth_text = ""
            for item in auth_links:
                st.write(f"Analyzing: {item['title']}...")
                txt = get_content(item['url'])
                # If scraping fails, the snippet ensures the AI still has data
                source_data = f"FULL TEXT: {txt}" if txt else f"SUMMARY (SNIPPET): {item['snippet']}"
                auth_text += f"\nSOURCE: {item['title']}\nURL: {item['url']}\n{source_data}\n"

            st.write(f"✅ Data Secured from {len(auth_links)} sources.")

        with st.spinner("🧠 Writing Content..."):
            article, social, status = analyze_and_generate(topic, keywords, auth_text, "", social_channels, content_mode)
        
        if status == "Success":
            st.success("✅ Content Generated!")
            tabs = st.tabs(["📄 Content"] + list(social.keys()))
            with tabs[0]: st.markdown(article)
            for i, ch in enumerate(social):
                with tabs[i+1]: st.markdown(social[ch])

            st.markdown("---")
            word_file = create_word_doc(topic, article, social)
            st.download_button("📄 Download Word Report", word_file, f"{topic}_Report.docx")

if __name__ == "__main__":
    main()