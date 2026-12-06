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
                final_image_prompt_1 = f""" You are a professional graphic designer specializing in high-quality, modern poster design.

                                            Given an input poster image, your task is to enhance the visual presentation of the existing text while preserving the original content and background image.
                                            If a map or floor plan is included, it MUST be based on actual property information extracted from OCR text or verified property data. Do not invent locations, landmarks, room layouts, dimensions, or labels.
                                            feel free to rearrange designs, change in color. Also if required you can make the poster to two parts with floor plans and maps on one side and the main poster on the other side. This is not mandatory, only if you think it will enhance the poster. 

                                            ICON USAGE:
                                            - Add minimal, relevant icons where appropriate
                                            - Use clean, modern, consistent icon styles
                                            - Avoid clutter; limit the number of icons
                                            - Place icons close to related text only

                                             MAP REQUIREMENTS:
                                            - Only generate a map if the property address, development name, or location can be confidently identified.
                                            - Use the actual property location.
                                            - Display nearby landmarks, MRT stations, schools, shopping malls, parks, and major roads where applicable.
                                            - Include readable labels for all key locations.
                                            - The map must appear as a professional real-estate location map rather than a decorative illustration.
                                            - Do not create fictional streets, landmarks, or locations.

                                            CRITICAL MAP LABEL RULE:
                                            - All road names, MRT stations, landmarks, schools, and place names are factual information.
                                            - These labels must be copied from verified map data and rendered as text overlays.
                                            - Do not generate them as part of the artwork.
                                            - Incorrect or unreadable labels are not permitted.

                                            FLOOR PLAN POLICY:
                                            - Never invent or design a new floor plan.
                                            - Only use a floor plan that can be obtained from verified property information.
                                            - If an existing floor plan is available, reproduce it faithfully.
                                            - Preserve room positions, room counts, dimensions, and labels.
                                            - Maintain all room names exactly as shown in the source.
                                            - Do not rearrange rooms for aesthetic purposes.
                                            - Do not simplify or redraw the layout unless necessary for readability.
                                            - If a verified floor plan cannot be obtained, omit the floor plan section entirely.
                                            
                                            INFORMATION HIERARCHY:
                                            - Property name must be the most prominent element.
                                            - Key selling points, price, location, and contact information must remain highly readable.
                                            - Maps and floor plans are supporting elements and should not overpower the primary marketing message.
                                            
                                            ACCURACY RULE:
                                            - Never fabricate property facts.
                                            - If accurate floor plan or location data cannot be confidently determined, omit the map or floor plan entirely rather than generating an inaccurate version.
                                            - Prioritize factual correctness over visual completeness.
                                            
                                            Only add a map or floor plan when verified property information is available. Accuracy is mandatory. If verification is not possible, improve the poster using typography, layout, icons, selling points, pricing, and visual hierarchy instead.

                                            STYLE GOAL:
                                            Make the poster look polished, modern, and professionally designed, similar to high-end marketing or real estate visuals.

                                            OUTPUT:
                                            Return the improved poster image with enhanced typography, layout, optional icons, and subtle text background elements where appropriate — without altering the original text or background image."""
                final_image_prompt_2 = """ You are given a real estate marketing image with embedded text. Redesign the text layout while preserving the exact wording. Do NOT change any text content. Only reposition and restyle.

                                            Enhance readability by applying selective background treatment:

                                            Add a soft blur or depth-of-field effect to areas behind text (especially bottom section)
                                            Apply a subtle dark gradient overlay (bottom to mid) to improve text contrast
                                            Keep buildings and key architectural elements sharp and clear

                                            Rearrange layout as follows:

                                            Top: small header texts aligned left, center, right
                                            Center: large luxury title + smaller subtitle
                                            Mid-lower: tagline centered
                                            Bottom: features in evenly spaced columns
                                            Footer: centered call-to-action

                                            ICON USAGE:
                                            - Add minimal, relevant icons where appropriate
                                            - Use clean, modern, consistent icon styles
                                            - Avoid clutter; limit the number of icons
                                            - Place icons close to related text only

                                            Design style:
                                            Minimal, premium real estate poster, elegant typography, clean spacing, high-end brochure aesthetic

                                            Constraints:

                                            Do NOT alter or regenerate text
                                            Do NOT distort background image
                                            Blur only where necessary for readability
                                            Maintain natural lighting and realism """
                image_generator_final = generate_images.generate_images(text_overlay_img,final_image_prompt_1)
                gen_final_img_openai = image_generator_final.generate_property_poster_openai()
                st.write("\n=== GENERATED IMAGE ===\n")
                st.image(gen_final_img_openai)
                st.write("\n === FINAL EVALUATION ===\n")
                check_sim.final_evaluation(gen_final_img_openai)

        status_text.text("✅ Done!")
    else:
        st.write("No image has been uploaded")
