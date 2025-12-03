import streamlit as st
from agents.copywriting_agent import CopywritingAgent

# Page Config
st.set_page_config(page_title="Mukokai AI Marketing", layout="wide")

st.title("🤖 Mukokai AI - Marketing Automation")

# Sidebar for navigation (will grow with more agents)
st.sidebar.title("Navigation")
option = st.sidebar.radio("Go to:", [
    "🤖 Agent Chef (Orchestrator)",
    "1. Copywriting IA", 
    "2. Vision IA", 
    "3. Search IA", 
    "4. Branding IA", 
    "5. Publication",
    "📊 Logs & Monitoring"
])

# Log Navigation
from utils.database import DatabaseManager
db = DatabaseManager()
db.log_app_event("NAVIGATION", f"User visited {option}")

if option == "📊 Logs & Monitoring":
    st.header("📊 Logs & Monitoring")
    
    tab1, tab2 = st.tabs(["Application Logs", "Agent Logs"])
    
    with tab1:
        st.subheader("Application Logs")
        app_logs = db.get_logs("app")
        st.dataframe(app_logs)
        
    with tab2:
        st.subheader("Agent Logs")
        agent_logs = db.get_logs("agent")
        st.dataframe(agent_logs)

elif option == "🤖 Agent Chef (Orchestrator)":
    st.header("🤖 Agent Chef (Orchestrator)")
    st.markdown("Chat with the Chief Agent to run your marketing campaigns.")
    
    # Database Integration
    from utils.database import DatabaseManager
    db = DatabaseManager()
    
    # Sidebar Session Management
    st.sidebar.markdown("---")
    st.sidebar.subheader("🗂️ Sessions")
    
    # Create New Session
    if st.sidebar.button("➕ New Chat"):
        new_id = db.create_session()
        st.session_state.current_session_id = new_id
        st.rerun()

    # Load Sessions
    sessions = db.get_all_sessions()
    session_options = {s[1]: s[0] for s in sessions} # Name -> ID
    
    selected_session_name = st.sidebar.selectbox(
        "History", 
        options=list(session_options.keys()), 
        index=0 if session_options else None
    )
    
    # Set Current Session
    if selected_session_name:
        current_session_id = session_options[selected_session_name]
        st.session_state.current_session_id = current_session_id
    elif not sessions:
        # Create default if none exist
        new_id = db.create_session("Default Session")
        st.session_state.current_session_id = new_id
        st.rerun()

    # Load Messages for Current Session
    if "current_session_id" in st.session_state:
        messages = db.get_session_messages(st.session_state.current_session_id)
        # If empty, add greeting
        if not messages:
            greeting = "Bonjour ! Je suis votre Chef Marketing. Que voulez-vous promouvoir aujourd'hui ?"
            db.add_message(st.session_state.current_session_id, "assistant", greeting)
            messages = [{"role": "assistant", "content": greeting}]
    else:
        messages = []

    # Display chat messages
    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("Ex: Je veux vendre des chaussures de sport rouges..."):
        # Save User Message
        db.add_message(st.session_state.current_session_id, "user", prompt)
        with st.chat_message("user"):
            st.markdown(prompt)

        # Call Orchestrator
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    from agent import MukokaiAgent
                    agent = MukokaiAgent()
                    
                    # Pass history to agent
                    response = agent.chat(prompt, messages)
                    
                    st.markdown(response)
                    # Save Assistant Message
                    db.add_message(st.session_state.current_session_id, "assistant", response)
                    
                except Exception as e:
                    st.error(f"Error: {e}")

elif option == "1. Copywriting IA":
    st.header("✍️ Agent 1: Copywriting IA")
    st.markdown("Generate optimized marketing text for Facebook, Instagram, and WhatsApp.")
    
    # Input Section
    col1, col2 = st.columns(2)
    with col1:
        description = st.text_area("Product Description", height=150, placeholder="Ex: Chaussures de running légères, rouges, pour marathon...")
    with col2:
        tone = st.selectbox("Tone", ["Pro", "Jeune & Dynamique", "Luxe", "Local & Authentique"])
        submit_btn = st.button("✨ Generate Campaign")

    # Processing
    if submit_btn and description:
        with st.spinner("Agent is writing creative content..."):
            try:
                # Initialize Agent
                agent = CopywritingAgent()
                results = agent.generate_campaign(description, tone)
                
                if "error" in results:
                    st.error(f"Error: {results['error']}")
                    with st.expander("Raw Response"):
                        st.write(results.get("raw_response"))
                else:
                    st.success("Content Generated Successfully!")
                    
                    # Display Results
                    c1, c2, c3 = st.columns(3)
                    
                    with c1:
                        st.info("📘 Facebook")
                        st.text_area("Content", results.get("facebook", ""), height=300)
                        
                    with c2:
                        st.warning("📸 Instagram")
                        st.text_area("Content", results.get("instagram", ""), height=300)
                        
                    with c3:
                        st.success("💬 WhatsApp")
                        st.text_area("Content", results.get("whatsapp", ""), height=300)
                        
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

elif option == "2. Vision IA":
    st.header("👁️ Agent 2: Vision IA")
    st.markdown("Analyze product images to detect type, logos, and watermarks.")
    
    uploaded_file = st.file_uploader("Upload Product Image", type=["jpg", "png", "jpeg"])
    
    if uploaded_file is not None:
        # Display Image
        st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
        
        if st.button("🔍 Analyze Image"):
            with st.spinner("Vision Agent is analyzing..."):
                try:
                    # Save temp file
                    import os
                    temp_path = f"temp_{uploaded_file.name}"
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    # Call Agent
                    from agents.vision_agent import VisionAgent
                    agent = VisionAgent()
                    results = agent.analyze_image(temp_path)
                    
                    # Cleanup
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
                    
                    if "error" in results:
                        st.error(f"Error: {results['error']}")
                    else:
                        st.success("Analysis Complete!")
                        
                        # Display Results
                        c1, c2 = st.columns(2)
                        with c1:
                            st.write("### 📦 Product Type")
                            st.info(results.get("product_type", "Unknown"))
                            
                            st.write("### 🎨 Characteristics")
                            st.write(results.get("visual_characteristics", "N/A"))
                            
                        with c2:
                            st.write("### 🚫 Risks")
                            if results.get("has_watermark"):
                                st.error("⚠️ Watermark Detected!")
                            else:
                                st.success("✅ No Watermark")
                                
                            logos = results.get("foreign_logos", [])
                            if logos:
                                st.warning(f"⚠️ Foreign Logos: {', '.join(logos)}")
                            else:
                                st.success("✅ No Foreign Logos")
                                
                        st.json(results)
                        
                except Exception as e:
                    st.error(f"An error occurred: {e}")

elif option == "3. Search IA":
    st.header("🌍 Agent 3: Web Search IA")
    st.markdown("Find similar, high-quality images from Google Images (Mocked).")
    
    search_query = st.text_input("Product Description for Search", placeholder="Ex: Black leather running shoes")
    
    if st.button("🔍 Find Images"):
        if search_query:
            with st.spinner("Searching and Filtering..."):
                try:
                    from agents.search_agent import SearchAgent
                    agent = SearchAgent()
                    results = agent.find_image(search_query)
                    
                    if "error" in results:
                        st.error(f"Error: {results['error']}")
                        st.write(results.get("raw"))
                    else:
                        st.success(f"Search Complete! Query: {results.get('query_used')}")
                        
                        # Display Best Image
                        best_url = results.get("best_image_url")
                        if best_url:
                            st.subheader("🏆 Best Match")
                            st.image(best_url, width=400)
                            st.success(f"Selected: {best_url}")
                        else:
                            st.warning("No suitable image found after filtering.")
                            
                        # Display Candidates
                        with st.expander("See all candidates"):
                            candidates = results.get("all_candidates", [])
                            if candidates:
                                cols = st.columns(len(candidates))
                                for idx, img in enumerate(candidates):
                                    with cols[idx % 3]:
                                        st.image(img.get('url'), caption=img.get('title'), use_column_width=True)
                            else:
                                st.write("No candidates returned.")
                                
                except Exception as e:
                    st.error(f"An error occurred: {e}")
        else:
            st.warning("Please enter a description.")

# Sidebar Configuration
st.sidebar.markdown("---")
st.sidebar.header("⚙️ Configuration")
company_name = st.sidebar.text_input("Company Name", "Mukokai Inc.")
uploaded_logo = st.sidebar.file_uploader("Upload Logo", type=["png", "jpg"])

if st.sidebar.button("Save Configuration"):
    import os
    import json
    
    config = {"company_name": company_name}
    
    if uploaded_logo:
        logo_path = f"logo_{uploaded_logo.name}"
        with open(logo_path, "wb") as f:
            f.write(uploaded_logo.getbuffer())
        config["logo_path"] = logo_path
        st.sidebar.success("Logo saved!")
    
    with open("branding_config.json", "w") as f:
        json.dump(config, f)
    st.sidebar.success("Config saved!")

# ... (Previous code) ...

elif option == "4. Branding IA":
    st.header("🎨 Agent 4: Branding & Reposting")
    st.markdown("Apply your logo and resize images for social media.")
    
    # Check config
    import os
    if not os.path.exists("branding_config.json"):
        st.warning("⚠️ Please configure your Company Name and Logo in the Sidebar first!")
    else:
        # Input: Image Source
        image_source = st.text_input("Image URL or Path (from Search/Vision)", placeholder="http://...")
        uploaded_image_branding = st.file_uploader("OR Upload an Image to Brand", type=["jpg", "png"])
        
        target_platform = st.selectbox("Target Platform", ["Instagram", "Facebook", "WhatsApp"])
        
        if st.button("✨ Apply Branding"):
            source = image_source
            if uploaded_image_branding:
                # Save temp
                source = f"temp_brand_{uploaded_image_branding.name}"
                with open(source, "wb") as f:
                    f.write(uploaded_image_branding.getbuffer())
            
            if source:
                with st.spinner(f"Branding for {target_platform}..."):
                    try:
                        from agents.branding_agent import BrandingAgent
                        agent = BrandingAgent()
                        results = agent.process_image(source, target_platform)
                        
                        if "error" in results:
                            st.error(f"Error: {results['error']}")
                        else:
                            st.success("Branding Applied!")
                            output_path = results.get("processed_image_path")
                            if output_path and os.path.exists(output_path):
                                st.image(output_path, caption=f"Ready for {target_platform}", use_column_width=True)
                            else:
                                st.warning("Image processed but path not found.")
                                st.json(results)
                                
                    except Exception as e:
                        st.error(f"An error occurred: {e}")
            else:
                st.warning("Please provide an image.")

elif option == "5. Publication":
    st.header("🚀 Agent 5: Publication (Automation)")
    st.markdown("Review and publish your content to social media (Simulated).")
    
    # Inputs
    col1, col2 = st.columns(2)
    with col1:
        pub_platform = st.selectbox("Select Platform", ["Facebook", "Instagram", "WhatsApp"])
        pub_text = st.text_area("Post Text", height=150, placeholder="Paste generated text here...")
    
    with col2:
        pub_image_path = st.text_input("Image Path", placeholder="Path to branded image (e.g., output/...)")
        uploaded_pub_image = st.file_uploader("OR Upload Final Image", type=["jpg", "png"])
    
    if st.button("🚀 Publish Now"):
        final_image = pub_image_path
        if uploaded_pub_image:
            final_image = f"temp_pub_{uploaded_pub_image.name}"
            with open(final_image, "wb") as f:
                f.write(uploaded_pub_image.getbuffer())
        
        if final_image and pub_text:
            with st.spinner(f"Publishing to {pub_platform}..."):
                try:
                    from agents.publication_agent import PublicationAgent
                    agent = PublicationAgent()
                    results = agent.publish(pub_platform, pub_text, final_image)
                    
                    if "error" in results:
                        st.error(f"Error: {results['error']}")
                    else:
                        st.balloons()
                        st.success(f"Published Successfully! ID: {results.get('post_id')}")
                        st.json(results)
                        
                except Exception as e:
                    st.error(f"An error occurred: {e}")
        else:
            st.warning("Please provide both text and an image.")
            
    # History
    st.markdown("---")
    st.subheader("📊 Publication History")
    import os
    import json
    if os.path.exists("publication_history.json"):
        with open("publication_history.json", "r") as f:
            history = json.load(f)
            st.table(history)
    else:
        st.info("No publications yet.")
