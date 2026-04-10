import cv2,easyocr,os
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv

class ocr_masking:
    def __init__(self,img):
        self.reader = easyocr.Reader(['en'])
        self.img = img
    
    def ocr_detection(self):
        # Convert uploaded file to NumPy array
        file_bytes = np.frombuffer(self.img.getvalue(), np.uint8)

        if file_bytes.size == 0:
            return "File buffer is empty."
        else:
            # Decode image using OpenCV
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

            # Display (OpenCV uses BGR, Streamlit expects RGB)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            results = self.reader.readtext(image_rgb)
            mask = np.zeros(image_rgb.shape[:2], dtype=np.uint8)
            mask_img = np.zeros(image_rgb.shape[:2], dtype=np.uint8)

            text_final = ""
            for (bbox, text, conf) in results:
                text_final = text_final + f"{text}" + "\n" 
                if conf > 0.5: # Only consider text with high confidence
                    # Get the corners of the bounding box and convert to integer coordinates
                    pts = np.array(bbox).astype(np.int32)
                    # Fill the bounding box area in the mask with white (255)
                    cv2.fillPoly(mask, [pts], 255)
                
                pts1 = np.array(bbox).astype(np.int32)
                cv2.fillPoly(mask_img, [pts1], 255)
            
            # Use OpenCV's inpainting for text removal
            # INPAINT_TELEA is one of the available inpainting algorithms
            mask_img = cv2.morphologyEx(mask_img, cv2.MORPH_CLOSE, np.ones((25,25), np.uint8))
            mask_img = cv2.dilate(mask_img, np.ones((35,35), np.uint8), iterations=1)
            output_img = cv2.inpaint(image_rgb, mask_img, 3, cv2.INPAINT_TELEA)
            #output_img = cv2.inpaint(image_rgb, mask_img, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
            text_final = self.generate_property_marketing_text(text_final)

            return output_img,text_final

    def generate_property_marketing_text(self,ocr_text):

        openai_key = os.getenv("OPEN_AI_KEY")
        client = OpenAI(api_key=f"{openai_key}")

        system_prompt = """
                Task:
            1. Clean the OCR text.
            2. Verify key project details online.
            3. Create SHORT poster-ready marketing copy.
            4. Add relevant verified details such as:
                - Location (district, address)
                - Developer (if available)
                - Tenure
                - Total units
                - Completion / TOP year
                - Nearby MRT stations
                - Nearby malls
                - Nearby schools
                - Nature parks (if applicable)
                - Key selling points

            Requirements:
            - Keep it concise (max 120–150 words).
            - Identify the property project name and Developer name.
            - Search online for accurate and updated information about this project.
            - Use strong, premium, persuasive tone.
            - No long paragraphs.
            - Use short lines or bullet points.
            - Highlight key selling points only.
            - Do NOT fabricate information.
            - Omit information if unsure.

            Structure:
            PROJECT NAME (Bold headline style)

            One-line tagline

            3–6 key highlight bullet points

            Strong call-to-action (1 line)
                """

        user_prompt = f"""
            You are a premium Singapore real estate marketing copywriter.

            OCR TEXT:
            \"\"\"
            {ocr_text}
            \"\"\"
            """

        response = client.chat.completions.create(
            model="gpt-4.1-nano",   # or "gpt-4.1"
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3  # lower temp = more factual
        )

        return response.choices[0].message.content