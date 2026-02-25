import streamlit as st
from PIL import Image

st.set_page_config(page_title="Upload Photo + Text", layout="centered")

st.title("Upload a Photo + Enter Text")

uploaded = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg", "webp"])
user_text = st.text_area("Enter your text (e.g., caption / prompt / bullet points)", height=140)

col1, col2 = st.columns(2)
with col1:
    submitted = st.button("Submit", type="primary")
with col2:
    clear = st.button("Clear")

if clear:
    st.session_state.clear()
    st.rerun()

if uploaded is not None:
    img = Image.open(uploaded)
    st.image(img, caption="Preview", use_container_width=True)
    st.write(f"**File:** {uploaded.name} | **Size:** {uploaded.size/1024:.1f} KB")

if submitted:
    if uploaded is None:
        st.error("Please upload an image before submitting.")
    elif not user_text.strip():
        st.error("Please enter some text before submitting.")
    else:
        st.success("Submitted!")
        st.write("### Your text")
        st.code(user_text)

        # Access raw bytes if you want to send to an API/model
        image_bytes = uploaded.getvalue()
        st.write(f"Image bytes length: {len(image_bytes)}")