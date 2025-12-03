import streamlit as st
import os
from src.orchestrator import Orchestrator
import tempfile

# Initialize Orchestrator
if 'orchestrator' not in st.session_state:
    st.session_state.orchestrator = Orchestrator()

st.set_page_config(page_title="AI Marketing Agent", layout="wide")

st.title("🤖 AI Marketing Agent System")
st.markdown("Generate multi-platform marketing campaigns in seconds.")

# Sidebar for inputs
with st.sidebar:
    st.header("Product Details")
    product_desc = st.text_area("Product Description", "Amazing leather shoes for men.")
    tone = st.selectbox("Tone", ["Professional", "Luxury", "Casual", "Funny"])
    
    uploaded_file = st.file_uploader("Upload Product Image", type=['jpg', 'png', 'jpeg'])
    uploaded_logo = st.file_uploader("Upload Logo", type=['png', 'jpg'])
    
    generate_btn = st.button("🚀 Generate Campaign")

if generate_btn and uploaded_file and uploaded_logo:
    with st.spinner("Agents are working..."):
        # Save uploaded files to temp
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_img:
            tmp_img.write(uploaded_file.getvalue())
            image_path = tmp_img.name
            
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_logo:
            tmp_logo.write(uploaded_logo.getvalue())
            logo_path = tmp_logo.name
            
        # Run Orchestrator
        try:
            results = st.session_state.orchestrator.run_campaign(product_desc, image_path, logo_path)
            
            # Display Results
            st.success("Campaign Generated Successfully!")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📸 Visuals")
                st.image(image_path, caption="Original Image")
                st.image(results['branded_image'], caption="Branded Image")
                
                st.subheader("🔍 Vision Analysis")
                st.json(results['vision'].dict())
                
            with col2:
                st.subheader("✍️ Copywriting")
                
                st.markdown("### Facebook")
                st.info(results['copy'].facebook_text)
                
                st.markdown("### Instagram")
                st.info(results['copy'].instagram_text)
                
                st.markdown("### WhatsApp")
                st.info(results['copy'].whatsapp_text)
                
            st.subheader("🌐 Publication Status")
            st.json(results['publication'])
            
        except Exception as e:
            st.error(f"An error occurred: {e}")
            
elif generate_btn:
    st.warning("Please upload both a product image and a logo.")
