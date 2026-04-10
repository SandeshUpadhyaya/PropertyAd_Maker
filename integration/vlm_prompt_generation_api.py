from gradio_client import Client
import io,base64,os
from PIL import Image

class vlm_prompt_generation_api:
    def __init__(self,img,user_text):
        api_value = os.getenv('URL_VLM_GRADIO')
        self.api = f'{api_value}'
        self.img = img
        self.user_txt = user_text
    
    def generate_prompt(self):
        client = Client(self.api)
        # Convert numpy -> PIL
        image_pil = Image.fromarray(self.img.astype("uint8"))
        buffer = io.BytesIO()
        image_pil.save(buffer, format="JPEG")
        img_str = base64.b64encode(buffer.getvalue()).decode()
        image_input = {
            "url": f"data:image/jpeg;base64,{img_str}"
        }        
        result = client.predict(image_input, self.user_txt,api_name='/predict')
        return result
