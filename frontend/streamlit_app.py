"""
NeuralJournal - Clean Production UI
All features visible and working
"""
import streamlit as st
import httpx
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="NeuralJournal - AI Life Operating System",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'conversation_id' not in st.session_state:
    st.session_state.conversation_id = None

# Beautiful CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Dark theme with better contrast */
    .stApp {
        background: linear-gradient(135deg, #0a0a0f 0%, #1a1a2e 100%);
        font-family: 'Inter', sans-serif;
        color: #ffffff !important;
    }
    
    /* All text white */
    p, div, span, label, li, td, th {
        color: #ffffff !important;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
    }
    
    /* Chat messages */
    .user-msg {
        background: linear-gradient(135deg, rgba(79, 172, 254, 0.3), rgba(79, 172, 254, 0.15));
        border-left: 4px solid #4facfe;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        color: #ffffff !important;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    .assistant-msg {
        background: linear-gradient(135deg, rgba(255, 107, 107, 0.2), rgba(255, 142, 83, 0.1));
        border-left: 4px solid #ff6b6b;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        color: #ffffff !important;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    .user-msg strong, .assistant-msg strong {
        color: #ffffff !important;
        font-weight: 700;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #ff6b6b, #ff8e53) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.75rem 1.5rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(255, 107, 107, 0.4) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 16px rgba(255, 107, 107, 0.6) !important;
    }
    
    /* Chat Input - Beautiful Modern Design */
    .stChatInput {
        position: fixed !important;
        bottom: 0 !important;
        left: 0 !important;
        right: 0 !important;
        background: linear-gradient(180deg, transparent 0%, rgba(10, 10, 15, 0.95) 20%, rgba(10, 10, 15, 1) 100%) !important;
        padding: 2rem !important;
        border-top: 1px solid rgba(79, 172, 254, 0.3) !important;
        backdrop-filter: blur(20px) !important;
        z-index: 999 !important;
    }
    
    .stChatInput > div {
        max-width: 1200px !important;
        margin: 0 auto !important;
    }
    
    .stChatInput input {
        background: rgba(30, 30, 50, 0.8) !important;
        border: 2px solid rgba(79, 172, 254, 0.3) !important;
        border-radius: 16px !important;
        color: #ffffff !important;
        padding: 1.2rem 1.5rem !important;
        font-size: 1rem !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4) !important;
    }
    
    .stChatInput input:focus {
        border-color: #4facfe !important;
        box-shadow: 0 0 0 3px rgba(79, 172, 254, 0.2), 0 8px 24px rgba(79, 172, 254, 0.3) !important;
        background: rgba(30, 30, 50, 0.95) !important;
    }
    
    .stChatInput input::placeholder {
        color: rgba(255, 255, 255, 0.5) !important;
        font-weight: 500 !important;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #16213e 0%, #0f3460 100%) !important;
        border-right: 1px solid rgba(79, 172, 254, 0.2) !important;
    }
    
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background: rgba(30, 30, 50, 0.6) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #4facfe !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: rgba(255, 255, 255, 0.7) !important;
        font-weight: 500 !important;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(30, 30, 50, 0.5) !important;
        border-radius: 12px !important;
        border: 2px dashed rgba(79, 172, 254, 0.3) !important;
        padding: 1rem !important;
    }
    
    [data-testid="stFileUploader"] label {
        color: #ffffff !important;
    }
    
    /* Info boxes */
    .stAlert {
        background: rgba(30, 30, 50, 0.8) !important;
        border-radius: 12px !important;
        border-left: 4px solid #4facfe !important;
        color: #ffffff !important;
    }
    
    /* Download button */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #4facfe, #00f2fe) !important;
        color: white !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    
    /* Success/Error messages */
    .stSuccess {
        background: rgba(40, 167, 69, 0.2) !important;
        border-left: 4px solid #28a745 !important;
        color: #ffffff !important;
    }
    
    .stError {
        background: rgba(220, 53, 69, 0.2) !important;
        border-left: 4px solid #dc3545 !important;
        color: #ffffff !important;
    }
    
    /* Captions */
    .caption, small {
        color: rgba(255, 255, 255, 0.6) !important;
    }
    
    /* Links */
    a {
        color: #4facfe !important;
        text-decoration: none !important;
    }
    
    a:hover {
        color: #00f2fe !important;
        text-decoration: underline !important;
    }
</style>
""", unsafe_allow_html=True)

# Helper functions
def check_backend_health():
    try:
        response = httpx.get(f"{BACKEND_URL}/health", timeout=5.0)
        return response.status_code == 200
    except:
        return False

def send_message(message: str):
    try:
        response = httpx.post(
            f"{BACKEND_URL}/api/chat/send",
            json={
                "message": message,
                "conversation_id": st.session_state.conversation_id,
                "use_memory": True
            },
            timeout=30.0
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

def upload_document(file):
    try:
        files = {"file": (file.name, file, file.type)}
        response = httpx.post(
            f"{BACKEND_URL}/api/memory/upload",
            files=files,
            data={"tags": ""},
            timeout=60.0
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Upload failed: {str(e)}")
        return None

def get_memory_stats():
    try:
        response = httpx.get(f"{BACKEND_URL}/api/memory/stats", timeout=10.0)
        response.raise_for_status()
        return response.json()
    except:
        return None

# ============================================
# SIDEBAR - ALL CONTROLS
# ============================================
with st.sidebar:
    st.title("⚡ NeuralJournal")
    st.markdown("**AI Life Operating System**")
    st.markdown("---")
    
    # Status
    backend_healthy = check_backend_health()
    status = "🟢 Online" if backend_healthy else "🔴 Offline"
    st.markdown(f"**Status:** {status}")
    
    stats = get_memory_stats()
    if stats:
        st.metric("Documents", stats.get("total_documents", 0))
        st.metric("Memory Chunks", stats.get("total_chunks", 0))
    
    st.markdown("---")
    
    # Upload Section
    st.markdown("### 📤 Upload Documents")
    uploaded_file = st.file_uploader(
        "Choose file",
        type=["pdf", "txt", "md", "docx"],
        help="Upload PDF, TXT, MD, or DOCX files"
    )
    
    if uploaded_file:
        if st.button("⚡ Upload & Process", use_container_width=True):
            with st.spinner("Processing..."):
                result = upload_document(uploaded_file)
                if result:
                    st.success(f"✅ {result['message']}")
                    st.balloons()
                    st.rerun()
    
    st.markdown("---")
    
    # Document Management
    st.markdown("### 📚 My Documents")
    try:
        response = httpx.get(f"{BACKEND_URL}/api/memory/documents", timeout=10.0)
        if response.status_code == 200:
            documents = response.json()
            
            if documents:
                for doc in documents[:5]:
                    with st.expander(doc['filename'][:30]):
                        st.caption(f"{doc.get('chunks_count', 0)} chunks")
                        if st.button("🗑️ Delete", key=f"del_{doc['id']}"):
                            try:
                                httpx.delete(f"{BACKEND_URL}/api/memory/documents/{doc['id']}", timeout=10.0)
                                st.success("Deleted!")
                                st.rerun()
                            except:
                                st.error("Failed")
                
                if len(documents) > 5:
                    st.caption(f"+ {len(documents) - 5} more")
            else:
                st.info("No documents yet")
    except:
        st.warning("Backend unavailable")
    
    st.markdown("---")
    
    # Morning Briefing
    st.markdown("### 📅 Morning Briefing")
    if st.button("🔄 Generate Briefing", use_container_width=True):
        with st.spinner("Generating..."):
            try:
                response = httpx.post(f"{BACKEND_URL}/api/briefing/generate", timeout=60.0)
                if response.status_code == 200:
                    st.success("✅ Generated!")
                    st.info("Check backend logs or API for briefing content")
            except Exception as e:
                st.error(f"Error: {e}")
    
    st.markdown("---")
    
    # Quick Actions
    st.markdown("### ⚙️ Quick Actions")
    
    # Export Chat
    if st.session_state.messages:
        if st.button("💾 Export Chat", use_container_width=True):
            chat_text = f"NeuralJournal Chat Export\n"
            chat_text += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            chat_text += "="*50 + "\n\n"
            
            for msg in st.session_state.messages:
                role = "You" if msg["role"] == "user" else "AI"
                chat_text += f"{role}:\n{msg['content']}\n\n"
                chat_text += "-"*50 + "\n\n"
            
            st.download_button(
                label="📥 Download TXT",
                data=chat_text,
                file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )
    
    # Clear Chat
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.conversation_id = None
        st.rerun()
    
    st.markdown("---")
    st.caption("v0.1.0")

# ============================================
# MAIN AREA - CHAT INTERFACE
# ============================================

# Header
st.title("⚡ NeuralJournal")
st.markdown("<h3 style='color: #ffffff; font-weight: 500; margin-top: -1rem;'>Your AI-Powered Life Operating System</h3>", unsafe_allow_html=True)
st.markdown("---")

# Display chat messages
if not st.session_state.messages:
    st.info("👋 **Welcome!** Upload documents in the sidebar and start chatting!")
    st.markdown("""
    **What can I do?**
    - 📤 Upload your documents (PDF, DOCX, TXT, MD)
    - 💬 Ask questions about your content
    - 🔍 Get answers with source citations
    - 📅 Generate morning briefings
    - 💾 Export conversations
    """)
else:
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f"""
            <div class="user-msg">
                <strong>You:</strong><br>
                {message["content"]}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="assistant-msg">
                <strong>🤖 AI:</strong><br>
                {message["content"]}
            </div>
            """, unsafe_allow_html=True)
            
            # Show sources
            if message.get("sources"):
                with st.expander(f"📚 View {len(message['sources'])} Sources"):
                    for i, source in enumerate(message["sources"], 1):
                        st.markdown(f"**Source {i}:** {source['source']}")
                        st.caption(f"Relevance: {source['similarity']:.0%}")
                        st.text(source['content'][:200] + "...")
                        st.markdown("---")

# Chat input - MUST BE AT ROOT LEVEL
user_input = st.chat_input("Ask me anything about your documents...")

if user_input:
    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    # Get AI response
    with st.spinner("🤔 Thinking..."):
        response = send_message(user_input)
        
        if response:
            st.session_state.conversation_id = response.get("conversation_id")
            st.session_state.messages.append({
                "role": "assistant",
                "content": response.get("response", ""),
                "sources": response.get("sources", [])
            })
    
    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #888; padding: 2rem;'>
    Built with ❤️ using FastAPI, ChromaDB, and Groq<br>
    <small>NeuralJournal v0.1.0 | Open Source | Your Data, Your Privacy</small>
</div>
""", unsafe_allow_html=True)