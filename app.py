
import streamlit as st
from pathlib import Path

from scanner.file_processor import process_zip


# Page configuration
st.set_page_config(
    page_title="RepoGuard AI",
    page_icon="🛡️",
    layout="wide"
)

# Application title
st.title("🛡️ RepoGuard AI")

st.write(
    "An AI-assisted Python source code security analyzer."
)

st.divider()

# Upload section
st.header("Upload Your Python Project")

uploaded_file = st.file_uploader(
    "Upload your project as a ZIP file",
    type=["zip"]
)

if uploaded_file is not None:

    st.write(f"**File:** {uploaded_file.name}")
    st.write(f"**Size:** {uploaded_file.size / 1024:.2f} KB")

    if st.button("Validate and Extract"):

        temp_dir = None

        try:
            with st.spinner("Validating ZIP and extracting Python files..."):

                temp_dir, python_files = process_zip(uploaded_file)

                st.success("ZIP validation successful!")

                st.subheader("Extraction Results")

                st.metric("Python files found", len(python_files))

                if python_files:

                    st.write("### Extracted files")

                    for file in python_files:
                        relative_path = Path(file).relative_to(temp_dir.name)
                        file_size = file.stat().st_size

                        st.write(
                            f"📄 {relative_path} — {file_size} bytes"
                        )

                else:
                    st.warning("No Python files found in this ZIP.")

        except (ValueError, OSError, RuntimeError) as error:
            st.error(f"ZIP processing failed: {error}")

        except Exception:
            st.error("An unexpected error occurred during ZIP processing.")

        finally:
            if temp_dir is not None:
                temp_dir.cleanup()
