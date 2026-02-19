# import streamlit as st
# import google.generativeai as genai
# import requests

# # ==========================================
# # ⚙️ CONFIGURATION & KEYS
# # ==========================================
# st.set_page_config(page_title="Q&A Generator", page_icon="❓", layout="wide")
# st.title("❓ Universal Q&A Answerer (Strict Brand Links)")
# st.markdown("### Solves: Item #6 (Answering Questions with Brand Links)")

# # 1. Get Keys from Session State (Homepage)
# if "GEMINI_API_KEY" in st.session_state and st.session_state["GEMINI_API_KEY"]:
#     genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
#     GOOGLE_API_KEY = st.session_state.get("GOOGLE_API_KEY", "")
#     SEARCH_ENGINE_ID = st.session_state.get("GOOGLE_CX_ID", "")
#     GEMINI_API_KEY = st.session_state["GEMINI_API_KEY"]
# else:
#     # Fallback/Manual Keys
#     with st.sidebar:
#         st.warning("⚠️ Keys not found in Session. Using defaults or manual input.")
#         GOOGLE_API_KEY = st.text_input("Google API Key")
#         SEARCH_ENGINE_ID = st.text_input("Search Engine ID")
#         GEMINI_KEY = st.text_input("Gemini API Key")
#         if GEMINI_KEY: 
#             genai.configure(api_key=GEMINI_KEY)
#             GEMINI_API_KEY = GEMINI_KEY

# # ==========================================
# # 🛠️ HELPER: STRICT SITE SEARCH
# # ==========================================
# def find_turacoz_link(topic):
#     """
#     1. Searches ONLY turacoz.com.
#     2. CHECKS if the found link is actually relevant.
#     3. If irrelevant (like Ghost Writing), it discards it.
#     """
#     if not GOOGLE_API_KEY or not SEARCH_ENGINE_ID:
#         return None, None # Keys missing

#     # 1. Search ONLY Turacoz
#     query = f"site:turacoz.com {topic}"
#     url = "https://www.googleapis.com/customsearch/v1"
    
#     # We fetch a few results to check them, but we only show ONE to the user.
#     params = {
#         'key': GOOGLE_API_KEY,
#         'cx': SEARCH_ENGINE_ID,
#         'q': query,
#         'num': 3 
#     }

#     try:
#         response = requests.get(url, params=params)
#         data = response.json()
        
#         if 'items' in data:
#             # 2. EXTRACT KEYWORDS (Simple logic)
#             # If user asks: "signs of breast cancer" -> keywords: ["breast", "cancer"]
#             # We ignore small words like "what", "is", "the"
#             topic_lower = topic.lower()
#             important_words = [w for w in topic_lower.split() if len(w) > 4]

#             # 3. FIND THE FIRST MATCHING LINK
#             for item in data['items']:
#                 title = item['title']
#                 link = item['link']
                
#                 # CHECK: Do words from the question appear in the Blog Title?
#                 # If the title is "Ghost Writing" and question is "Breast Cancer", this fails (Good!)
#                 if any(word in title.lower() for word in important_words):
#                     return title, link
                    
#     except:
#         pass
    
#     return None, None # No relevant blog found (Returns Homepage)

# # ==========================================
# # 📝 APP INTERFACE
# # ==========================================
# col1, col2 = st.columns(2)

# with col1:
#     question = st.text_area(
#         "Paste the Question here:", 
#         height=150, 
#         placeholder="e.g. What are the signs of breast cancer?"
#     )

# with col2:
#     tone = st.selectbox(
#         "Select Tone:", 
#         ["Helpful Expert (Soft Sell)", "Direct & Professional", "Debate/Opinionated", "Simple & Educational"]
#     )
    
#     platform_hint = st.text_input(
#         "Platform (Optional):",
#         placeholder="e.g. LinkedIn, Quora..."
#     )

# # ==========================================
# # 🚀 GENERATION LOGIC
# # ==========================================
# if st.button("🚀 Generate Answer"):
#     if not question:
#         st.warning("⚠️ Please paste a question first.")
#     else:
#         with st.spinner("🧠 Searching Turacoz.com for matching articles..."):
            
#             # --- STEP 1: FIND RELEVANT LINK ---
#             blog_title, blog_link = find_turacoz_link(question)
            
#             # Logic for Link Insertion
#             if blog_link:
#                 # Found a MATCHING blog (e.g., Breast Cancer)
#                 link_footer = f"\n\n**💡 Read more in our detailed guide:** [{blog_title}]({blog_link})"
#                 status_msg = f"✅ Found relevant blog: {blog_title}"
#             else:
#                 # No match found (or only irrelevant ones found) -> Use Homepage
#                 link_footer = "\n\n**💡 For expert medical writing support, visit:** [www.turacoz.com](https://www.turacoz.com)"
#                 status_msg = "ℹ️ No exact blog match found. Using Homepage link."

#             # --- STEP 2: GENERATE ANSWER ---
#             try:
#                 model_name = st.session_state.get("GEMINI_MODEL_NAME", "gemini-2.5-flash")
#                 model = genai.GenerativeModel(model_name)
                
#                 prompt = f"""
#                 ACT AS: Senior Medical Consultant at Turacoz.
#                 TASK: Answer this question authoritatively.
                
#                 QUESTION: "{question}"
#                 PLATFORM: {platform_hint if platform_hint else "General"}
#                 TONE: {tone}
                
#                 INSTRUCTIONS:
#                 1. Answer DIRECTLY in the first sentence.
#                 2. Use professional formatting (bullet points).
#                 3. Do NOT mention a "link" or "contact us" in the text body (I will append it automatically).
#                 4. Keep it under 200 words.
#                 """
                
#                 response = model.generate_content(prompt)
                
#                 # Combine Text + Link
#                 final_output = response.text + link_footer
                
#                 # --- STEP 3: DISPLAY RESULTS ---
#                 st.success("✅ Answer Generated!")
#                 st.caption(status_msg)
                
#                 # Render as Clickable Markdown
#                 st.markdown("### 👁️ Answer:")
#                 st.markdown(final_output)
                
#             except Exception as e:
#                 st.error(f"Error: {str(e)}")


import streamlit as st
import google.generativeai as genai
import requests

# ==========================================
# ⚙️ CONFIGURATION & KEYS
# ==========================================
st.set_page_config(page_title="Q&A Generator", page_icon="❓", layout="wide")
st.title("❓ Universal Q&A Answerer (Smart Search)")
st.markdown("### Solves: Item #6 (Finds the EXACT blog link)")

# 1. Get Keys from Session State (Homepage)
if "GEMINI_API_KEY" in st.session_state and st.session_state["GEMINI_API_KEY"]:
    genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
    GOOGLE_API_KEY = st.session_state.get("GOOGLE_API_KEY", "")
    SEARCH_ENGINE_ID = st.session_state.get("GOOGLE_CX_ID", "")
    GEMINI_API_KEY = st.session_state["GEMINI_API_KEY"]
else:
    # Fallback/Manual Keys
    with st.sidebar:
        st.warning("⚠️ Keys not found in Session. Using defaults or manual input.")
        GOOGLE_API_KEY = st.text_input("Google API Key")
        SEARCH_ENGINE_ID = st.text_input("Search Engine ID")
        GEMINI_KEY = st.text_input("Gemini API Key")
        if GEMINI_KEY: 
            genai.configure(api_key=GEMINI_KEY)
            GEMINI_API_KEY = GEMINI_KEY

# ==========================================
# 🛠️ HELPER: SMART KEYWORD SEARCH
# ==========================================
def get_search_keywords(user_question):
    """Uses Gemini to turn a long question into crisp search keywords."""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = f"""
        Extract the main topic keywords from this question for a Google Search.
        Return ONLY the keywords (max 3-4 words). No extra text.
        
        Question: "{user_question}"
        Keywords:
        """
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return user_question # Fallback to original if AI fails

def find_turacoz_link(user_question):
    """
    1. Converts Question -> Keywords (e.g. "Breast Cancer Risk")
    2. Searches turacoz.com for those KEYWORDS.
    """
    if not GOOGLE_API_KEY or not SEARCH_ENGINE_ID:
        return None, None, "No API Keys"

    # STEP 1: Get Smart Keywords
    keywords = get_search_keywords(user_question)
    
    # STEP 2: Search Turacoz with Keywords
    query = f"site:turacoz.com {keywords}"
    url = "https://www.googleapis.com/customsearch/v1"
    
    # Check Top 5 Results internally to find the best match
    params = {
        'key': GOOGLE_API_KEY,
        'cx': SEARCH_ENGINE_ID,
        'q': query,
        'num': 5 
    }

    try:
        response = requests.get(url, params=params)
        data = response.json()
        
        if 'items' in data:
            # Return the TOP result found for these keywords
            # Since we searched specific keywords, the top result is usually the right blog.
            return data['items'][0]['title'], data['items'][0]['link'], keywords
                    
    except Exception as e:
        return None, None, str(e)
    
    return None, None, keywords # Found nothing

# ==========================================
# 📝 APP INTERFACE
# ==========================================
col1, col2 = st.columns(2)

with col1:
    question = st.text_area(
        "Paste the Question here:", 
        height=150, 
        placeholder="e.g. What are the signs of breast cancer?"
    )

with col2:
    tone = st.selectbox(
        "Select Tone:", 
        ["Helpful Expert (Soft Sell)", "Direct & Professional", "Debate/Opinionated", "Simple & Educational"]
    )
    
    platform_hint = st.text_input(
        "Platform (Optional):",
        placeholder="e.g. LinkedIn, Quora..."
    )

# ==========================================
# 🚀 GENERATION LOGIC
# ==========================================
if st.button("🚀 Generate Answer"):
    if not question:
        st.warning("⚠️ Please paste a question first.")
    else:
        with st.spinner("🧠 Extracting keywords & Searching Turacoz..."):
            
            # --- STEP 1: FIND RELEVANT LINK ---
            blog_title, blog_link, search_term = find_turacoz_link(question)
            
            # Logic for Link Insertion
            if blog_link:
                # Found a MATCHING blog
                link_footer = f"\n\n**💡 Read more in our detailed guide:** [{blog_title}]({blog_link})"
                status_msg = f"✅ Found Blog for keywords '{search_term}': {blog_title}"
            else:
                # No match found -> Use Homepage
                link_footer = "\n\n**💡 For expert medical writing support, visit:** [www.turacoz.com](https://www.turacoz.com)"
                status_msg = f"ℹ️ Searched for keywords '{search_term}' but found no specific blog. Using Homepage."

            # --- STEP 2: GENERATE ANSWER ---
            try:
                model_name = st.session_state.get("GEMINI_MODEL_NAME", "gemini-2.5-flash")
                model = genai.GenerativeModel(model_name)
                
                prompt = f"""
                ACT AS: Senior Medical Consultant at Turacoz.
                TASK: Answer this question authoritatively.
                
                QUESTION: "{question}"
                PLATFORM: {platform_hint if platform_hint else "General"}
                TONE: {tone}
                
                INSTRUCTIONS:
                1. Answer DIRECTLY in the first sentence.
                2. Use professional formatting (bullet points).
                3. Do NOT mention a "link" or "contact us" in the text body (I will append it automatically).
                4. Keep it under 200 words.
                """
                
                response = model.generate_content(prompt)
                
                # Combine Text + Link
                final_output = response.text + link_footer
                
                # --- STEP 3: DISPLAY RESULTS ---
                st.success("✅ Answer Generated!")
                st.caption(status_msg)
                
                # Render as Clickable Markdown
                st.markdown("### 👁️ Answer:")
                st.markdown(final_output)
                
            except Exception as e:
                st.error(f"Error: {str(e)}")