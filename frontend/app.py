"""
Streamlit Frontend for YouTube Video Summarizer
Calls the FastAPI backend via REST API
"""
import streamlit as st
import requests
import time
from pathlib import Path

# Backend API URL (can be configured via environment variable)
import os
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Page configuration
st.set_page_config(
    page_title="YouTube Video Summarizer",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stProgress > div > div > div > div {
        background-color: #667eea;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.title("🎥 YouTube Video Summarizer")
st.markdown("""
**AI-powered video transcription and summarization - 100% Offline!**

This frontend connects to the FastAPI backend for processing.
""")

# Check backend connectivity
try:
    health_response = requests.get(f"{API_URL}/api/health", timeout=2)
    if health_response.status_code == 200:
        st.success(f"✅ Connected to backend at {API_URL}")
    else:
        st.error(f"⚠️ Backend responded with status {health_response.status_code}")
except requests.exceptions.RequestException as e:
    st.error(f"❌ Cannot connect to backend at {API_URL}. Please ensure the backend is running.")
    st.info("To start the backend: `cd backend && python api.py`")
    st.stop()

# Sidebar settings
st.sidebar.header("⚙️ Settings")

st.sidebar.subheader("Speech-to-Text Model")
stt_model = st.sidebar.selectbox(
    "Whisper Model Size",
    ["tiny", "base", "small", "medium", "large"],
    index=2,
    help="Larger models are more accurate but slower"
)

model_info = {
    "tiny": "⚡ Fastest (~70MB)",
    "base": "⚡ Fast (~140MB)",
    "small": "✅ Recommended (~470MB)",
    "medium": "🎯 Accurate (~1.5GB)",
    "large": "🎯 Most Accurate (~3GB)"
}
st.sidebar.info(model_info[stt_model])

st.sidebar.subheader("Processing Device")
device = st.sidebar.selectbox(
    "Device",
    ["cpu", "cuda"],
    index=0,
    help="Use CUDA for GPU acceleration"
)

st.sidebar.subheader("Summarization Settings")
sum_model = st.sidebar.selectbox(
    "Model",
    ["sshleifer/distilbart-cnn-12-6", "facebook/bart-large-cnn"],
    index=0,
)

detail_level = st.sidebar.selectbox(
    "Summary Detail Level",
    ["detailed", "balanced", "concise"],
    index=0,
    help="Choose how comprehensive the summary should be"
)

detail_info = {
    "detailed": "📖 Most comprehensive (~600 tokens)",
    "balanced": "⚖️ Moderate detail (~350 tokens)",
    "concise": "⚡ Brief overview (~200 tokens)"
}
st.sidebar.info(detail_info[detail_level])

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Backend Info")
try:
    health = requests.get(f"{API_URL}/api/health").json()
    st.sidebar.metric("Active Jobs", health.get("active_jobs", 0))
    st.sidebar.metric("API Version", health.get("version", "unknown"))
except:
    st.sidebar.warning("Cannot fetch backend stats")

# Main content
st.markdown("---")

# URL input
url = st.text_input(
    "🔗 Enter YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=...",
    help="Paste a public YouTube video URL"
)

# Process button
col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    process_button = st.button("🚀 Summarize Video", type="primary", use_container_width=True)
with col2:
    if st.button("🗑️ Clear Results", use_container_width=True):
        if 'job_id' in st.session_state:
            del st.session_state['job_id']
        if 'result' in st.session_state:
            del st.session_state['result']
        st.rerun()

# Processing logic
if process_button and url:
    # Clear previous results
    if 'result' in st.session_state:
        del st.session_state['result']
    
    try:
        # Submit job to backend
        st.markdown("### 📤 Submitting to Backend...")
        
        response = requests.post(
            f"{API_URL}/api/summarize",
            json={
                "url": url,
                "stt_model": stt_model,
                "sum_model": sum_model,
                "device": device,
                "detail_level": detail_level
            },
            timeout=10
        )
        
        if response.status_code != 200:
            st.error(f"Backend error: {response.json().get('detail', 'Unknown error')}")
            st.stop()
        
        job_data = response.json()
        job_id = job_data["job_id"]
        st.session_state['job_id'] = job_id
        
        st.success(f"✓ Job submitted! ID: {job_id}")
        
        # Poll for status
        st.markdown("### ⏳ Processing...")
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        while True:
            status_response = requests.get(f"{API_URL}/api/status/{job_id}")
            if status_response.status_code != 200:
                st.error("Failed to get job status")
                break
            
            status_data = status_response.json()
            
            # Update UI
            progress = status_data["progress"]
            progress_bar.progress(progress / 100)
            status_text.text(f"Status: {status_data['message']} ({progress}%)")
            
            # Check if completed or failed
            if status_data["status"] == "completed":
                st.session_state['result'] = status_data
                status_text.empty()
                st.success("✅ Processing complete!")
                st.rerun()
                break
            elif status_data["status"] == "failed":
                st.error(f"❌ Processing failed: {status_data.get('error', 'Unknown error')}")
                break
            
            # Wait before next poll
            time.sleep(2)
        
    except requests.exceptions.Timeout:
        st.error("⏱️ Request timed out. The backend might be busy.")
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Connection error: {str(e)}")
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")

elif process_button and not url:
    st.warning("⚠️ Please enter a YouTube URL first!")

# Display results
st.markdown("---")

if 'result' in st.session_state:
    result = st.session_state['result']
    
    st.markdown("## 📊 Results")
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["📝 Summary", "📄 Full Transcript", "ℹ️ Job Info"])
    
    with tab1:
        st.markdown("### Summary")
        
        summary = result.get("summary", "")
        
        # Summary statistics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Summary Length", f"{len(summary)} chars")
        with col2:
            st.metric("Word Count", f"{len(summary.split())} words")
        with col3:
            transcript_len = len(result.get("transcript", ""))
            if transcript_len > 0:
                compression = (1 - len(summary) / transcript_len) * 100
                st.metric("Compression", f"{compression:.1f}%")
        
        st.markdown("---")
        
        # Display summary with clean, readable styling
        st.markdown(f'''
        <div style="
            background-color: #ffffff;
            color: #1a1a1a;
            padding: 2rem;
            border-radius: 0.5rem;
            border: 2px solid #e0e0e0;
            line-height: 1.8;
            font-size: 16px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        ">
            {summary}
        </div>
        ''', unsafe_allow_html=True)
        
        st.markdown("")
        
        # Download button
        st.download_button(
            label="⬇️ Download Summary",
            data=summary,
            file_name="summary.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    with tab2:
        st.markdown("### Full Transcript")
        transcript = result.get("transcript", "")
        st.markdown(f"**Length:** {len(transcript)} characters")
        st.markdown("---")
        
        st.text_area(
            "Transcript",
            transcript,
            height=400,
            label_visibility="collapsed"
        )
        
        st.download_button(
            label="⬇️ Download Transcript",
            data=transcript,
            file_name="transcript.txt",
            mime="text/plain"
        )
    
    with tab3:
        st.markdown("### Job Information")
        st.json({
            "job_id": result["job_id"],
            "status": result["status"],
            "progress": result["progress"],
            "created_at": time.ctime(result["created_at"]),
            "completed_at": time.ctime(result["completed_at"]) if result.get("completed_at") else "N/A",
            "processing_time": f"{result['completed_at'] - result['created_at']:.2f}s" if result.get("completed_at") else "N/A"
        })

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <p>Frontend: Streamlit | Backend: FastAPI | Models: Faster Whisper + DistilBART</p>
    <p>All processing happens on the backend server</p>
</div>
""", unsafe_allow_html=True)

