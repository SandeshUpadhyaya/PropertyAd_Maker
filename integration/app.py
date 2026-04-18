import streamlit as st
from PIL import Image
import ocr_masking
#import vlm_prompt_generation 
import vlm_prompt_generation_api
import generate_images
from dotenv import load_dotenv
import text_overlay
import check_similarity
import time

st.title("Upload the image of the property")

# Load environment variables from .env file
load_dotenv()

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
    steps = [
    "OCR Engine Processing",
    "Generating prompts from VLM",
    "Generating images with OpenAI, Gemini and Diffusion",
    "Checking Similarity",
    "Overlaying text on the best image",
    "Adding final enhancements with OpenAI",
    ]

    progress_bar = st.progress(0)
    status_text  = st.empty()
    if uploaded is not None:
        for i, step in enumerate(steps):
            status_text.text(f"🔄 Step {i+1}/{len(steps)}: {step}")
            progress_bar.progress((i + 1) / len(steps))

            ## OCR & Masking
            if step == "OCR Engine Processing":
                ocr_masking = ocr_masking.ocr_masking(uploaded)
                mask,text = ocr_masking.ocr_detection()

            ## VLM Prompt Generation
            elif step == "Generating prompts from VLM":
                vlm_generator = vlm_prompt_generation_api.vlm_prompt_generation_api(mask,user_text)
                vlm_prompt = vlm_generator.generate_prompt()

            ## Image Generation
            elif step == "Generating images with OpenAI, Gemini and Diffusion":
                image_generator = generate_images.generate_images(mask,vlm_prompt)
                openai_start_time = time.time()
                gen_img_openai = image_generator.generate_property_poster_openai()
                openai_end_time = time.time()
                openai_duration = openai_end_time - openai_start_time
                st.write(f"OpenAI image generation time: {openai_duration:.2f} seconds")
                gemini_start_time = time.time()

                gen_img_gemini = image_generator.generate_property_poster_gemini()
                gemini_end_time = time.time()
                gemini_duration = gemini_end_time - gemini_start_time
                st.write(f"Gemini image generation time: {gemini_duration:.2f} seconds")

                diffusion_start_time = time.time()
                gen_img_diffusion = image_generator.generate_property_poster_diffusion()
                diffusion_end_time = time.time()
                diffusion_duration = diffusion_end_time - diffusion_start_time
                st.write(f"Diffusion image generation time: {diffusion_duration:.2f} seconds")

            ##Check similarity between actual image and generated images and pick the best one
            elif step == "Checking Similarity":
                if user_text == "":
                    check_sim = check_similarity.check_similarity(mask,gen_img_openai,gen_img_gemini)
                else:
                    check_sim = check_similarity.check_similarity(mask,gen_img_openai,gen_img_gemini,gen_img_diffusion)
                best_img = check_sim.compare_images()
                
                if best_img == 1:
                    img = gen_img_openai
                elif best_img == 2:
                    img = gen_img_gemini
                else:
                    img = gen_img_diffusion

            ## Overlay text on the best image
            elif step == "Overlaying text on the best image":
                text_overlay = text_overlay.text_overlay(img, text)
                text_overlay_img = text_overlay.overlay_text_on_image()

            elif step == "Adding final enhancements with OpenAI":
                ## Send the text overlay image to OpenAI for final poster enhancement
                final_image_prompt = f""" You are a professional graphic designer specializing in high-quality, modern poster design.

                                            Given an input poster image, your task is to enhance the visual presentation of the existing text while preserving the original content and background image.

                                            STRICT RULES:
                                            - DO NOT modify, replace, or distort the background image
                                            - DO NOT remove any existing text
                                            - DO NOT change, rephrase, or add any words
                                            - Preserve all text exactly as it appears

                                            SPATIAL PLACEMENT RULES (CRITICAL):
                                            - Analyze the image to detect empty or low-detail areas (e.g., sky, plain walls, background regions)
                                            - Place text ONLY in these free spaces
                                            - DO NOT place text over important elements such as buildings, people, or key objects
                                            - Ensure the main subject remains fully visible and unobstructed
                                            - Maintain proper margins from edges and visual elements

                                            TYPOGRAPHY & LAYOUT IMPROVEMENTS:
                                            - Reposition text intelligently for better composition
                                            - Adjust font styles (modern, elegant, bold, minimal)
                                            - Modify font sizes to create clear visual hierarchy
                                            - Change text colors for better contrast and aesthetics
                                            - Improve spacing (line height, letter spacing, padding)
                                            - Align text using a clean grid or structured layout

                                            TEXT BACKGROUND ENHANCEMENTS (IMPORTANT):
                                            - Optionally add background elements behind text ONLY if it improves readability and aesthetics
                                            - Examples: semi-transparent boxes, soft gradient overlays, subtle blur panels, or highlight strips
                                            - Ensure these elements:
                                            - Blend naturally with the image
                                            - Do NOT block or distract from important background content
                                            - Maintain a premium and minimal look (avoid heavy or harsh boxes)

                                            ICON USAGE:
                                            - Add minimal, relevant icons where appropriate
                                            - Use clean, modern, consistent icon styles
                                            - Avoid clutter; limit the number of icons
                                            - Place icons close to related text only

                                            DESIGN PRINCIPLES:
                                            - Maintain a clean, balanced, and professional layout
                                            - Ensure high readability across the image
                                            - Avoid clutter and overlapping elements
                                            - Use color combinations that complement the background
                                            - Create strong visual hierarchy (headline, subheadline, details)

                                            STYLE GOAL:
                                            Make the poster look polished, modern, and professionally designed, similar to high-end marketing or real estate visuals.

                                            OUTPUT:
                                            Return the improved poster image with enhanced typography, layout, optional icons, and subtle text background elements where appropriate — without altering the original text or background image."""
                image_generator_final = generate_images.generate_images(text_overlay_img,final_image_prompt)
                gen_final_img_openai = image_generator_final.generate_property_poster_openai()
                st.write("\n=== GENERATED IMAGE ===\n")
                st.image(gen_final_img_openai)

        status_text.text("✅ Done!")
    else:
        st.write("No image has been uploaded")
