import io
import torch
import numpy as np
from PIL import Image
import lpips
from skimage.metrics import structural_similarity as ssim
from transformers import CLIPProcessor, CLIPModel, AutoProcessor, AutoModel

class check_similarity:
   
    def __init__(self,act_img,openai_img,gemini_img,dif_img=None):
        self.act_img = act_img
        self.openai_img = openai_img
        self.gemini_img = gemini_img
        self.dif_img = dif_img
        # ---- Load Models (do this once) ----
        self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-large-patch14")
        self.clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-large-patch14")

        self.dino_model = AutoModel.from_pretrained("facebook/dinov2-large")
        self.dino_processor = AutoProcessor.from_pretrained("facebook/dinov2-large")

        self.lpips_fn = lpips.LPIPS(net="alex")


    # ---- Similarity Functions ----
    def clip_similarity(self,img1, img2):
        inputs = self.clip_processor(images=[img1, img2], return_tensors="pt")
        with torch.no_grad():
            outputs = self.clip_model.vision_model(**inputs)         # Use vision_model directly
            features = outputs.pooler_output                    # Extract tensor explicitly

        features = torch.nn.functional.normalize(features, dim=-1)
        similarity = (features[0] @ features[1]).item()
        return similarity      # Check the actual output

    def ssim_similarity(self,img1, img2):
        img1 = np.array(img1.resize((512, 512)).convert("L"))
        img2 = np.array(img2.resize((512, 512)).convert("L"))
        score, _ = ssim(img1, img2, full=True)
        return score

    def lpips_similarity(self,img1, img2):
        def to_tensor(img):
            img = img.resize((512, 512)).convert("RGB")
            img = torch.tensor(np.array(img)).permute(2, 0, 1).float() / 127.5 - 1.0
            return img.unsqueeze(0)
        return self.lpips_fn(to_tensor(img1), to_tensor(img2)).item()

    def dino_similarity(self,img1, img2):
        inputs = self.dino_processor(images=[img1, img2], return_tensors="pt")
        outputs = self.dino_model(**inputs)
        features = outputs.last_hidden_state[:, 0]
        features = features / features.norm(dim=-1, keepdim=True)
        return (features[0] @ features[1]).item()

    # ---- Helper: Convert any image type to PIL ----
    def to_pil(self,img):
        if isinstance(img, str):
            return Image.open(img).convert("RGB")       # File path string
        elif isinstance(img, Image.Image):
            return img.convert("RGB")                   # Already PIL
        elif isinstance(img, np.ndarray):
            return Image.fromarray(img.astype("uint8")).convert("RGB")  # Numpy array
        elif isinstance(img, bytes):
            return Image.open(io.BytesIO(img)).convert("RGB")           # Bytes
        else:
            raise TypeError(f"Unsupported image type: {type(img)}")

    # ---- Main: Compare input image vs AI generated images ----
    def compare_images(self):
        """
        input_img       : numpy array, PIL Image, or bytes
        generated_imgs  : list of images (numpy array, PIL Image, or bytes)
        """
        # weights = {
        #     "clip"  : 0.40,   # 40% weightage
        #     "dino"  : 0.40,   # 40% weightage
        #     "ssim"  : 0.10,   # 10% weightage
        #     "lpips" : 0.10,   # 10% weightage
        # }

        weights = {
                    "clip"  : 0.50,   # 40% weightage
                    "dino"  : 0.50,   # 40% weightage
                }

        input_pil = self.to_pil(self.act_img)
        if self.dif_img == None:
            generated_imgs = [self.openai_img, self.gemini_img]
        else:
            generated_imgs = [self.openai_img, self.gemini_img, self.dif_img]
        results = []
        for i, gen_img in enumerate(generated_imgs):
            gen_pil = self.to_pil(gen_img)

            # scores = {
            #     "clip"  : self.clip_similarity(input_pil, gen_pil),
            #     "ssim"  : self.ssim_similarity(input_pil, gen_pil),
            #     "lpips" : self.lpips_similarity(input_pil, gen_pil),  # Lower = more similar
            #     "dino"  : self.dino_similarity(input_pil, gen_pil)
            # }

            scores = {
                    "clip"  : self.clip_similarity(input_pil, gen_pil),
                    "dino"  : self.dino_similarity(input_pil, gen_pil)
                    }

            # Weighted score
            # weighted_score = (
            #     weights["clip"]  * scores["clip"]  +
            #     weights["dino"]  * scores["dino"]  +
            #     weights["ssim"]  * scores["ssim"]  +
            #     weights["lpips"] * scores["lpips"]
            # )

            weighted_score = (
                            weights["clip"]  * scores["clip"]  +
                            weights["dino"]  * scores["dino"] 
                        )

            results.append({"image_index": i, "scores": scores, "weighted_score": weighted_score})
            
            #print(f"Image {i+1} → CLIP: {scores['clip']:.4f} | SSIM: {scores['ssim']:.4f} | LPIPS: {1 - scores['lpips']:.4f} | DINO: {scores['dino']:.4f} | Weighted: {weighted_score:.4f}")
            print(f"Image {i+1} → CLIP: {scores['clip']:.4f}  | DINO: {scores['dino']:.4f} | Weighted: {weighted_score:.4f}")
        
        # Pick the best image based on weighted score
        best = max(results, key=lambda x: x["weighted_score"])
        print(f"\n✅ Best Image → Image {best['image_index'] + 1} with Weighted Score: {best['weighted_score']:.4f}")

        return best['image_index'] + 1

    def final_evaluation(self,img):
        input_pil = self.to_pil(self.act_img)
        gen_pil = self.to_pil(img) 
        scores = {
                "ssim"  : self.ssim_similarity(input_pil, gen_pil),
                "lpips" : self.lpips_similarity(input_pil, gen_pil),  # Lower = more similar
                }

        print(f"Image → SSIM: {scores['ssim']:.4f} | LPIPS: {1 - scores['lpips']:.4f}")