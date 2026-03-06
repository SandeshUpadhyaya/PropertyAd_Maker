import time,base64,os,io
from openai import OpenAI
from google import genai
from google.genai import types
from gradio_client import Client
from PIL import Image

class generate_images:
    def __init__(self,img,prompt_txt):
        self.img = img
        self.prompt_txt = prompt_txt
    
    def generate_property_poster_openai(self):

        client = OpenAI(api_key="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")
        global total_execution_time_seconds
        start_time = time.time()
        result = client.images.edit(
            model="gpt-image-1-mini",
            image=[
                open(self.img, "rb"),
            ],
            prompt=self.prompt_txt,
            size="1024x1024",
            background="opaque"
        )
        end_time = time.time()
        execution_time = end_time - start_time
        total_execution_time_seconds += execution_time

        image_base64 = result.data[0].b64_json
        image_bytes = base64.b64decode(image_base64)

        # output_path = f"property_ad_poster_openai_{iteration_index}.png"
        # with open(output_path, "wb") as f:
        #     f.write(image_bytes)

        return image_bytes

    def generate_property_poster_gemini(self):
        global total_execution_time_seconds
        start_time = time.time()

        client_gemini = genai.Client(api_key="Gemini API Key")
        response = client_gemini.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=[self.prompt_txt, self.img],
            config=types.GenerateContentConfig(
            response_modalities=['TEXT', 'IMAGE'],
            image_config=types.ImageConfig(
                aspect_ratio="1:1",
                image_size="1K")
            )
        )

        end_time = time.time()
        execution_time = end_time - start_time
        total_execution_time_seconds += execution_time

        for part in response.parts:
            if part.inline_data is not None:
                # Correctly access image bytes from inline_data
                image_bytes = part.inline_data.data

        # output_path = f"property_ad_poster_gemini_{iteration_index}.png"
        # generated_image_found = False
        # for part in response.parts:
        #     if part.inline_data is not None:
        #         # Correctly access image bytes from inline_data
        #         image_bytes = part.inline_data.data
        #         with open(output_path, "wb") as f:
        #             f.write(image_bytes)
        #         generated_image_found = True
        #         break
        # if not generated_image_found:
        #     print(f"Warning: Gemini did not return an image for iteration {iteration_index}. Text response: {response.text}")
        #     return None, execution_time

        return image_bytes
    
    def generate_property_poster_diffusion(self):
        api_value = os.getenv("URL_DIFFUSION_GRADIO")
        client = Client(api_value)
        image_pil = Image.fromarray(self.img.astype("uint8"))
        buffer = io.BytesIO()
        image_pil.save(buffer, format="JPEG")
        img_str = base64.b64encode(buffer.getvalue()).decode()
        image_input = {
            "url": f"data:image/jpeg;base64,{img_str}"
        }        
        result = client.predict(image_input,self.prompt_txt,api_name='/predict')
        return result