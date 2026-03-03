import streamlit as st
from PIL import Image
import ocr_masking
#import vlm_prompt_generation 
import vlm_prompt_generation_api

st.title("Upload the image of the property")

# ---------- SESSION STATE INIT ----------
if "clear_flag" not in st.session_state:
    st.session_state.clear_flag = False

if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

# ---------- CLEAR LOGIC (RUNS FIRST) ----------
if st.session_state.clear_flag:
    st.session_state.text_input = ""
    st.session_state.uploader_key += 1
    st.session_state.clear_flag = False


# ---------- WIDGETS ----------
uploaded = st.file_uploader(
    "Upload image",
    type=["png", "jpg", "jpeg"],
    key=f"uploaded_{st.session_state.uploader_key}"
)

user_text = st.text_area(
    "Enter text",
    key="text_input"
)

col1, col2 = st.columns(2)

with col1:
    submitted = st.button("Submit")

with col2:
    if st.button("Clear"):
        st.session_state.clear_flag = True
        st.rerun()


# ---------- PREVIEW ----------
if uploaded:
    img = Image.open(uploaded)
    st.image(img)

# ---------- SUBMIT ----------
if submitted:
    st.success("Submitted!")
    if uploaded is not None:
        ocr_masking = ocr_masking.ocr_masking(uploaded)
        mask,text = ocr_masking.ocr_detection()
        # st.image(mask)
        # st.write("Text in the image :")
        # st.write(f"{text}\n")
        vlm_generator = vlm_prompt_generation_api.vlm_prompt_generation_api(mask)
        vlm_prompt = vlm_generator.generate_prompt()
        st.write("\n=== FINAL GENERATION PROMPT ===\n")
        st.write(f"{vlm_prompt}")
    else:
        st.write("No image has been uploaded")    
    st.write(user_text)

