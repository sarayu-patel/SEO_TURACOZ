import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="Classified Ads", page_icon="📢", layout="wide")
st.title("📢 Classified Ads Writer")
st.markdown("### Solves: Item #8 (Classified Ads Posting)")

# --- 1. SETUP ---
if "GEMINI_API_KEY" in st.session_state:
    genai.configure(api_key=st.session_state["GEMINI_API_KEY"])
else:
    st.error("⚠️ API Key missing.")
    st.stop()

# --- 2. INPUTS ---
col1, col2 = st.columns(2)
with col1:
    service = st.text_input("Service/Product Name:", placeholder="e.g. Medical Writing Course")
    location = st.text_input("Target Location:", placeholder="e.g. New Delhi / Online")
with col2:
    price = st.text_input("Price / Offer:", placeholder="e.g. 20% Off this month")
    contact = st.text_input("Contact Info:", placeholder="Email or Phone")

details = st.text_area("Key Features (Bullet points):", height=100)

# --- 3. GENERATION ---
if st.button("🚀 Create Ad Copy"):
    prompt = f"""
    ACT AS: Copywriter for Classified Ads.
    PRODUCT: {service}
    LOCATION: {location}
    OFFER: {price}
    CONTACT: {contact}
    DETAILS: {details}
    
    TASK: Write 3 variations of a Classified Ad (Craigslist/Gumtree style):
    1. Short & Punchy
    2. Detailed & Benefit-driven
    3. 'Urgent' Call to Action
    
    Format clearly with Headlines and Body text.
    """
    
    with st.spinner("Writing ads..."):
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt)
        st.success("✅ Ads Created!")
        st.markdown(response.text)