import torch
from PIL import Image
from transformers import AutoProcessor, LlavaForConditionalGeneration

class vlm_prompt_generation:
    def __init__(self,image):
        MODEL_ID = "llava-hf/llava-1.5-7b-hf"
        self.DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
        # Load once (do this once at startup)
        self.model = LlavaForConditionalGeneration.from_pretrained(
            MODEL_ID,
            torch_dtype=torch.float16 if self.DEVICE == "cuda" else torch.float32,
            low_cpu_mem_usage=True)
        self.processor = AutoProcessor.from_pretrained(MODEL_ID,
            use_fast=False,torch_dtype=torch.float16,
    device_map="auto",
    load_in_4bit=True )
        self.model.to(self.DEVICE)
        self.image = image

    def vlm_prompt_pack(self, image, max_new_tokens: int = 500) -> str:
        INSTRUCTION = (
                "You are a senior architectural photographer and real-estate visual analyst.\n"
                    "Your task is to extract a MAXIMALLY DETAILED, FACTUAL description of the image.\n"
                    "This description will be used to generate a NEW, SIMILAR image for a real-estate poster.\n"
                    "Return output in exactly these sections:\n"
                    "SCENE: (5-6 sentences)\n"
                    "ARCHITECTURE_STYLE:\n"
                "- Building type\n"
                "- Overall architectural style \n"
                "- Shape, massing, and geometry \n"
                "FACADE_MATERIALS: \n"
                    "- Exterior wall colors and finishes \n"
                    "- Window styles and glass characteristics \n"
                    "- Balcony materials and railings \n"
                    "STRUCTURAL_ELEMENTS: \n"
                    "- Balcony layout and repetition \n"
                    "- Roofline and edges \n"
                    "- Vertical and horizontal lines \n"
                    "KEY_OBJECTS: (bullets)\n"
                    "LIGHTING_COLOR: (bullets)\n"
                    "COMPOSITION_CAMERA: (bullets)\n"
                    "MATERIALS_TEXTURES: (bullets)\n"
                    "NEGATIVES: (bullets of what to avoid)\n"
                )
        #image = Image.open(image_path).convert("RGB")
        image = image.convert("RGB")
        text = f"USER: <image>\n{INSTRUCTION}\nASSISTANT:"

        inputs = self.processor(text=text, images=image, return_tensors="pt").to(
            self.model.device if self.DEVICE == "cuda" else self.DEVICE
        )

        with torch.no_grad():
            out = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)

        return self.processor.decode(out[0], skip_special_tokens=True)    
    
    def generate_prompt(self):
        
        prompt_pack = self.vlm_prompt_pack(self.image)
        return (
            "Create a high-quality photorealistic property image similar to the reference.\n"
            "Keep architecture style, composition, lighting, and materials consistent.\n"
            "No text, no logos, no watermark, no signage, no people.\n\n"
            "Use the following description:\n"
            f"{prompt_pack}\n\n"
            "Style: professional real-estate photography, sharp focus, realistic lighting."
        )
