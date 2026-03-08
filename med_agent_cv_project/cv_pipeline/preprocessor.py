import cv2
import os

def enhance_image(input_path, output_path):
    # 1. READ the original image
    img = cv2.imread(input_path, cv2.IMREAD_GRAYSCALE)
    
    if img is None:
        print(f"Error: Could not read image at {input_path}")
        return
        
    # 2. Apply CLAHE (Enhancement)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced = clahe.apply(img)
    
    # 3. Denoise
    denoised = cv2.GaussianBlur(enhanced, (5, 5), 0)
    
    # 4. WRITE to the output path (Make sure the folder exists first!)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cv2.imwrite(output_path, denoised)