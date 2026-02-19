import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="Banner Copywriter", page_icon="🖼️", layout="wide")
st.title("🖼️ Banner Ad Copy Generator")
st.markdown("### Solves: Item #9 (Banner Submission Text)")
st.info("💡 **Purpose:** Generates the Headlines, Sub-text, and CTAs for your marketing banners. Pass this text to your design team.")

# --- 1. SETUP ---
if "GEMINI_API_KEY" in st.session_state:
    genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
else:
    st.error("⚠️ API Key missing. Please set it on the Home Page.")
    st.stop()

# --- 2. INPUTS ---
col1, col2 = st.columns(2)
with col1:
    topic = st.text_input("Campaign Topic:", placeholder="e.g. Clinical Trial Management Course")
    target_audience = st.text_input("Target Audience:", placeholder="e.g. Life Science Graduates")
with col2:
    key_benefit = st.text_input("Key Benefit/USP:", placeholder="e.g. 100% Placement Assistance")
    cta_text = st.text_input("Desired Call to Action:", placeholder="e.g. Register Now / Download Brochure")

# --- 3. GENERATION ---
if st.button("🚀 Generate Ad Copy"):
    if not topic:
        st.warning("Please enter a topic.")
    else:
        prompt = f"""
        ACT AS: Senior Marketing Copywriter.
        TOPIC: {topic}
        AUDIENCE: {target_audience}
        BENEFIT: {key_benefit}
        CTA: {cta_text}
        
        TASK: Write high-conversion text copy for 3 specific banner sizes.
        
        ---------------------------------------------
        1. LEADERBOARD BANNER (728x90 px)
        *Context: Long thin strip at top of websites.*
        - Headline: (Must be very short, under 8 words)
        - CTA Button: (2 words)
        
        ---------------------------------------------
        2. MEDIUM RECTANGLE (300x250 px)
        *Context: Sidebar box, allows for more detail.*
        - Catchy Headline: (Punchy question or statement)
        - Sub-text: (Explain the '{key_benefit}' clearly in 1 sentence)
        - CTA Button: (Action oriented)
        
        ---------------------------------------------
        3. PINTEREST / INSTAGRAM STORY (Vertical)
        *Context: Mobile full screen, needs to stop the scroll.*
        - The "Hook" (Top text): (Stop the user from scrolling)
        - 3 Bullet Points: (Fast facts)
        - Bottom CTA: (Urgent instruction)
        - 5 SEO Hashtags: (For visibility)
        ---------------------------------------------
        """
        
        with st.spinner("Writing persuasive copy..."):
            model = genai.GenerativeModel('gemini-2.5-flash')
            response = model.generate_content(prompt)
            st.success("✅ Banner Text Generated!")
            st.markdown(response.text)
            st.markdown("---")
            st.info("🎨 **Next Step:** Send this text to your Graphic Designer to place on the images.")