
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="RepoGuard AI",
    page_icon="🛡️",
    layout="wide"
)

# Application title
st.title("🛡️ RepoGuard AI")

# Introduction
st.write(
    "An AI-assisted Python source code security analyzer."
)

st.divider()

# Project upload section
st.header("Upload Your Python Project")

uploaded_file = st.file_uploader(
    "Upload your project as a ZIP file",
    type=["zip"]
)

if uploaded_file is not None:
    st.success(f"Uploaded: {uploaded_file.name}")
    st.write(f"File size: {uploaded_file.size / 1024:.2f} KB")

    st.info("ZIP validation and security scanning will be implemented next.")
else:
    st.info("Upload a ZIP file containing your Python project to begin.")
