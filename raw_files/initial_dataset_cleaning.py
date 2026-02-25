import os 
import cv2
import easyocr
import numpy as np

reader = easyocr.Reader(['en'])

folder = "Dataset"
ocr_path = "ocr_results"
img_path = "images"
mask_path = "mask"
img_cnt = 1

for filename in os.listdir(folder):
    image_path = os.path.join(folder, filename)
    img = cv2.imread(image_path)
    cv2.imwrite(os.path.join(img_path, f"{img_cnt}_img.jpg"), img)
    results = reader.readtext(img)

    mask = np.zeros(img.shape[:2], dtype=np.uint8)

    with open(os.path.join(ocr_path, f"{img_cnt}_result.txt"), "w", encoding="utf-8") as f:
        for (bbox, text, conf) in results:
            # f.write(f"Text: '{text}', Confidence: {conf:.4f}, Bounding Box: {bbox}\n")
            f.write(f"{text}\n")
            if conf > 0.5: # Only consider text with high confidence
                # Get the corners of the bounding box and convert to integer coordinates
                pts = np.array(bbox).astype(np.int32)
                # Fill the bounding box area in the mask with white (255)
                cv2.fillPoly(mask, [pts], 255)

    cv2.imwrite(os.path.join(mask_path, f"{img_cnt}_mask.jpg"), mask)

    print(f"Iteration completed for image {img_cnt}")

    img_cnt += 1

