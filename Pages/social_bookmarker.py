import streamlit as st
import google.generativeai as genai
import os

st.set_page_config(page_title="Social Bookmarker", page_icon="🔖")

st.title("🔖 Smart Social Bookmark Agent")
st.markdown("Create unique Titles, Descriptions, and Tags for link submissions instantly.")

# --- 1. LOAD KEYS ---
if "GEMINI_API_KEY" in st.session_state:
    api_key = st.session_state["GEMINI_API_KEY"]
else:
    st.error("⚠️ Keys not found! Go to Home page.")
    st.stop()

# --- 2. INPUTS ---
col1, col2 = st.columns([3, 1])
with col1:
    url = st.text_input("🔗 Paste the Turacoz Blog URL here:")
    key_focus = st.text_input("🎯 Main Topic (e.g., Cervical Cancer EU):")
with col2:
    platform_count = st.slider("Variations Needed:", 1, 5, 3)

# --- 3. LOGIC ---
if st.button("Generate Bookmark Details"):
    if not url or not key_focus:
        st.warning("⚠️ Please enter both URL and Topic.")
    else:
        try:
            genai.configure(api_key=api_key)
            
            # --- ✅ FIX: USING YOUR VERIFIED MODEL ---
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            prompt = f"""
            I am submitting this URL to social bookmarking sites (like Reddit, Scoop.it, Pinterest).
            URL: {url}
            Topic: {key_focus}
            
            Please generate {platform_count} DISTINCT sets of submission details.
            
            For EACH set (labeled Option 1, Option 2, etc.), provide:
            1. A Catchy Title (under 60 chars)
            2. An Engaging Description (2 sentences max, SEO optimized)
            3. 10 Relevant Hashtags
            
            Make sure each set is unique so I don't get flagged for duplicate content.
            """
            
            with st.spinner("🤖 Writing with gemini-2.5-flash..."):
                response = model.generate_content(prompt)
                st.success("Generation Complete!")
                st.markdown("### 📋 Copy These Results:")
                st.markdown(response.text)
                
        except Exception as e:
            st.error(f"An error occurred: {e}")