# import all the necessary libraries
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import io

st.set_page_config(page_title="SpectraBatch Pro", layout="wide")
st.title("🔬 Multi-Spectrum Overlay Tool")

# --- SIDEBAR: UPLOAD & GLOBAL SETTINGS ---
st.sidebar.header("1. Upload Data")
uploaded_files = st.sidebar.file_uploader(
    "Select JASCO CSV files", 
    type=['csv'], 
    accept_multiple_files=True
)

# Global Graph Controls
st.sidebar.header("2. Graph Labels")
main_title = st.sidebar.text_input("Main Graph Title", "Spectral Comparison")
x_label = st.sidebar.text_input("X-Axis Title", "Wavelength (nm)")
y_label = st.sidebar.text_input("Y-Axis Title", "Absorbance (a.u.)")

# Legend Controls (Dynamic)
custom_labels = {}
if uploaded_files:
    with st.sidebar.expander("3. Rename Legend Entries"):
        st.write("Edit the names as you want them to appear in the legend:")
        for f in uploaded_files:
            # Create a text input for every file, defaulting to its filename
            custom_labels[f.name] = st.text_input(f"Label for {f.name}", f.name)

# --- MAIN AREA: PLOTTING ---
if uploaded_files:
    fig, ax = plt.subplots(figsize=(12, 7))
    success_count = 0

    for uploaded_file in uploaded_files:
        try:
            # Parsing Logic (Robust for JASCO format)
            raw_bytes = uploaded_file.getvalue()
            text_content = raw_bytes.decode('latin-1').splitlines()
            
            start_idx = next((i + 1 for i, line in enumerate(text_content) if 'XYDATA' in line), None)
            
            if start_idx:
                data_body = "\n".join(text_content[start_idx:])
                df = pd.read_csv(io.StringIO(data_body), sep=';', header=None, 
                                 names=['Wavelength', 'Intensity'], dtype=str)
                
                # Fix European Decimal Issue
                df['Wavelength'] = pd.to_numeric(df['Wavelength'].str.replace(',', '.'), errors='coerce')
                df['Intensity'] = pd.to_numeric(df['Intensity'].str.replace(',', '.'), errors='coerce')
                df = df.dropna().sort_values('Wavelength')

                # PLOT using the custom label from our dictionary
                display_name = custom_labels.get(uploaded_file.name, uploaded_file.name)
                ax.plot(df['Wavelength'], df['Intensity'], label=display_name, linewidth=2)
                success_count += 1
        
        except Exception as e:
            st.error(f"Error in {uploaded_file.name}: {e}")

    # Finalize Aesthetics
    if success_count > 0:
        ax.set_title(main_title, fontsize=16, fontweight='bold')
        ax.set_xlabel(x_label, fontsize=12)
        ax.set_ylabel(y_label, fontsize=12)
        
        # Place legend outside to prevent overlapping with data
        ax.legend(title="Samples", bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.grid(True, linestyle='--', alpha=0.5)
        
        # Show plot
        st.pyplot(fig)
        
        # Download combined plot
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=300, bbox_inches='tight')
        st.download_button(
            label="📥 Download High-Res Overlay", 
            data=img_buffer.getvalue(), 
            file_name="combined_spectra.png",
            mime="image/png"
        )
else:
    st.info("Please upload one or more CSV files in the sidebar to begin.")