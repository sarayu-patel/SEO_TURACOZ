import streamlit as st
import google.generativeai as genai
import os

st.set_page_config(page_title="Microblog Generator", page_icon="🐦")

st.title("🐦 Microblog & Social Content Agent")
st.markdown("Turn long reports or articles into viral social media posts instantly.")

# --- 1. LOAD KEYS ---
if "GEMINI_API_KEY" in st.session_state:
    api_key = st.session_state["GEMINI_API_KEY"]
else:
    st.error("⚠️ Keys not found! Go to Home page.")
    st.stop()

# --- 2. INPUTS ---
st.subheader("1. Source Material")
source_text = st.text_area("📄 Paste your Article, Abstract, or Report text here:", height=200)

st.subheader("2. Platform Settings")
col1, col2 = st.columns(2)
with col1:
    content_type = st.selectbox("Select Platform:", 
                                ["Twitter Thread (X)", "LinkedIn Post", "Instagram Caption", "Facebook Update"])
with col2:
    tone = st.selectbox("Select Tone:", ["Professional & Medical", "Engaging & Viral", "Urgent & News-focused"])

# --- 3. LOGIC ---
if st.button("✨ Generate Social Content"):
    if not source_text:
        st.warning("⚠️ Please paste some text to analyze first.")
    else:
        try:
            genai.configure(api_key=api_key)
            
            # --- ✅ FIX: USING YOUR VERIFIED MODEL ---
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            prompt = f"""
            ACT AS: Social Media Manager for Turacoz Healthcare Solutions.
            SOURCE TEXT: "{source_text[:5000]}"
            
            TASK: Create a {content_type} based on the text above.
            TONE: {tone}
            
            SPECIFIC GUIDELINES:
            - If Twitter: Create a numbered thread (1/5, 2/5...). Maximum 280 chars per tweet. Use hashtags.
            - If LinkedIn: Use bullet points for readability. Professional but engaging. Add a 'Call to Action'.
            - If Instagram: Start with a 'Hook' line. Use emojis. Add 20 relevant hashtags at the bottom.
            
            OUTPUT:
            """
            
            with st.spinner("🤖 Analyzing with gemini-2.5-flash..."):
                response = model.generate_content(prompt)
                
                st.success("✅ Draft Generated!")
                st.markdown("---")
                st.markdown(response.text)
                st.markdown("---")
                st.caption("Copy and paste this directly to your social media scheduler.")
                
        except Exception as e:
            st.error(f"An error occurred: {e}")