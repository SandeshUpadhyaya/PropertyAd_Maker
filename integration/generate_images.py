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

        openai_key = os.getenv("OPEN_AI_KEY")
        client = OpenAI(api_key=f"{openai_key}")
        # Convert numpy → PIL and force RGB
        if isinstance(self.img, Image.Image):
            image_pil = self.img.convert("RGB")
        else:
            image_pil = Image.fromarray(self.img.astype("uint8")).convert("RGB")
        buffer = io.BytesIO()
        image_pil.save(buffer, format="JPEG")
        buffer.seek(0)
        # IMPORTANT: give the buffer a filename so MIME type is detected
        buffer.name = "image.jpg"
        result = client.images.edit(
            model="gpt-image-2",
            image=[buffer],
            prompt=self.prompt_txt,
            size="1024x1024",
            background="opaque"
        )
        image_base64 = result.data[0].b64_json
        image_bytes = base64.b64decode(image_base64)

        return image_bytes

    def generate_property_poster_gemini(self):
        
        gemini_key = os.getenv("GEMINI_KEY")
        client_gemini = genai.Client(api_key=f"{gemini_key}")
        # convert numpy/PIL → bytes
        buffer = io.BytesIO()
        try:
            Image.fromarray(self.img).save(buffer, format="PNG")
        except Exception as e:
            self.img.save(buffer, format="PNG")
        image_bytes = buffer.getvalue()
        response = client_gemini.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=[self.prompt_txt, 
                      types.Part.from_bytes(
                            data=image_bytes,
                            mime_type="image/png"
                            )],
            config=types.GenerateContentConfig(
            response_modalities=['TEXT', 'IMAGE'],
            image_config=types.ImageConfig(
                aspect_ratio="1:1",
                image_size="1K")
            )
        )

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
        result = client.predict(image_input,self.prompt_txt,api_name='/diffusion_model')
        return result