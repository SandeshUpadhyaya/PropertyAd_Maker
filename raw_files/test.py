from gradio_client import Client, handle_file
import cv2
from PIL import Image
import os,io,base64

api='https://1c390d5d9a72e71176.gradio.live/'
client = Client(api)
# img_path = os.path.join(os.getcwd(),'4_img.jpg')
# img = Image.open(img_path)
# img = cv2.imread("4_img.jpg")
# img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
# pil_image = Image.fromarray(img)

image = Image.open("4_img.jpg")

buffer = io.BytesIO()
image.save(buffer, format="JPEG")
img_str = base64.b64encode(buffer.getvalue()).decode()
image_input = {
    "url": f"data:image/jpeg;base64,{img_str}"
}
result = client.predict(image_input,api_name='/predict')
print(result)