# Property Ad maker
A Vision–Language Framework for Automated Property Advertisement Transformation

## SECTION 1 : PROJECT TITLE
## SEEING, MASKING, & REWRITING


<img width="865" height="451" alt="image" src="https://github.com/user-attachments/assets/8185933f-97f4-4c1f-ac0d-b5d89a9e69c3" />

## SECTION 2 : EXECUTIVE SUMMARY / PAPER ABSTRACT
Property agents in Singapore are expected to produce highquality marketing creatives for every listing, yet most operate without dedicated design support, resulting in timeconsuming manual effort and inconsistent visual output across the industry. This paper presents an automated multimodal pipeline that transforms an existing property advertisement into a refreshed, marketing-ready creative with minimal user input. The system first applies EasyOCR and OpenCV inpainting to extract factual listing text and produce a clean property image, then uses a LLaVA-based vision–language model to generate a structured architectural prompt that guides downstream image synthesis. Three generative models such as OpenAI gptimage-1-mini, Gemini 2.5 Flash Image, and RealVisXL v4.0 via Stable Diffusion were use to produce candidate images in parallel, from which the best output is selected using a weighted perceptual similarity framework combining CLIP, DINOv2, SSIM, and LPIPS. GPT-4-generated marketing copy is then overlaid onto the selected image using an algorithmic layout engine, followed by a final AI-assisted poster enhancement pass. Experimental evaluation across five runs on 200 Singapore property advertisements shows that Gemini 2.5 Flash Image achieves the highest weighted similarity score of 0.518 while delivering the fastest average runtime of 14.4 seconds, demonstrating that instruction-tuned multimodal generation models outperform prompt-conditioned diffusion pipelines for this task.

## SECTION 3 : CREDITS / PROJECT CONTRIBUTION

| Official Full Name  | Student ID (MTech Applicable)  | Work Items (Who Did What) | Email (Optional) |
| :------------ |:---------------:| :-----| :-----|
| JIA XINGJIE | A0139137A | Ideation, Creation of workflow for generation of the image, Similarity score checking| e0003022@u.nus.edu |
| SANDESH SREEPATHY UPADHYAYA | A0327834X | Ideation, Creation of OCR pipeline and VLM model, Integration into a single pipeline | e1456589@u.nus.edu|
| THUN ZHEN HONG | A0331639B | Ideation , Creation of mask recommender model, Generation of the final image  | e1582495@u.nus.edu |
