import streamlit as st 
import httpx
import os

st.set_page_config(page_title="Morning Briefing", page_icon="📅", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.markdown("# ⚡ Morning Briefing")
st.markdown("Your AI-generated daily briefing")

# Generate button
col1, col2, col3 = st.columns([1, 2, 1])
with col1:
    if st.button("🔄 Generate New Briefing", use_container_width=True):
        with st.spinner("Generating your briefing..."):
            try:
                response = httpx.post(
                    f"{BACKEND_URL}/api/briefing/generate",
                    timeout=60.0
                )
                if response.status_code == 200:
                    st.success("✅ Briefing generated!")
                    st.rerun()
                else:
                    st.error(f"Error: {response.status_code}")
            except Exception as e:
                st.error(f"Error: {e}")

st.markdown("---")

# Fetch and display latest briefing
try:
    response = httpx.get(f"{BACKEND_URL}/api/briefing/formatted", timeout=10.0)
    if response.status_code == 200:
        data = response.json()
        
        # Display formatted briefing
        st.markdown(data.get("formatted_text", "No briefing available yet"))
        
    else:
        st.info("👋 No briefing generated yet. Click 'Generate New Briefing' above!")
        
except Exception as e:
    st.warning(f"Could not fetch briefing: {e}")
    st.info("Make sure the backend is running!")

# Show raw data in expander
with st.expander("🔍 View Raw Data"):
    try:
        response = httpx.get(f"{BACKEND_URL}/api/briefing/latest", timeout=10.0)
        if response.status_code == 200:
            st.json(response.json())
    except:
        st.write("No data available")
