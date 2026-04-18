import easyocr
import cv2
import numpy as np

reader = easyocr.Reader(['en'])

image = cv2.imread("image.jpg")

results = reader.readtext("image.jpg")

boxes = []

for (bbox, text, prob) in results:

    (tl, tr, br, bl) = bbox

    x1 = int(tl[0])
    y1 = int(tl[1])
    x2 = int(br[0])
    y2 = int(br[1])

    boxes.append((x1,y1,x2,y2))

mask = np.zeros(image.shape[:2], dtype=np.uint8)

for (x1,y1,x2,y2) in boxes:

    cv2.rectangle(mask,(x1,y1),(x2,y2),255,-1)

cv2.imwrite("mask.png",mask)

from diffusers import StableDiffusionInpaintPipeline
from PIL import Image
import torch

pipe = StableDiffusionInpaintPipeline.from_pretrained(
    "runwayml/stable-diffusion-inpainting",
    torch_dtype=torch.float16
)

image = Image.open("image.jpg")
mask = Image.open("mask.png")

result = pipe(
    prompt="clean real estate exterior photo with natural sky and buildings",
    image=image,
    mask_image=mask
).images[0]

result.save("clean_output.png")