import cv2
import os
import numpy as np

def detect_and_measure(processed_gray_path, original_color_path):
    print(f"Running Advanced Biomarker CV Engine on {original_color_path}...")
    
    color_img = cv2.imread(original_color_path)
    gray_img = cv2.imread(processed_gray_path, cv2.IMREAD_GRAYSCALE)
    
    if color_img is None or gray_img is None:
        return {"error": "Could not load images"}

    annotated_path = "data/processed_images/annotated_anomaly.jpg"
    img_area = color_img.shape[0] * color_img.shape[1]
    
    # Initialize the new hardcore metrics dictionary
    cv_metrics = {
        "otsu_bbox": "None", "otsu_area": 0, "circularity": 0.0,
        "tissue_red_pct": 0, "tissue_yellow_pct": 0, "tissue_black_pct": 0,
        "hsv_bbox": "None", "hsv_area": 0,
        "annotated_path": annotated_path,
        "cv_method": "Biomarker Ensemble (Circularity + RYB + HSV)"
    }

    # =================================================================
    # ENGINE 1: Structural Analysis & Circularity (For Oncology & Wounds)
    # =================================================================
    print("-> Engine 1: Calculating Structural Geometry & Circularity...")
    blurred = cv2.GaussianBlur(gray_img, (15, 15), 0)
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    contours_otsu, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if contours_otsu:
        largest_otsu = max(contours_otsu, key=cv2.contourArea)
        area_otsu = cv2.contourArea(largest_otsu)
        
        if 500 < area_otsu < (img_area * 0.8):
            perimeter = cv2.arcLength(largest_otsu, True)
            x, y, w, h = cv2.boundingRect(largest_otsu)
            
            # --- THE MATH FLEX: Circularity Index ---
            circularity = 0.0
            if perimeter > 0:
                circularity = (4 * np.pi * area_otsu) / (perimeter * perimeter)
            
            cv2.rectangle(color_img, (x, y), (x+w, y+h), (0, 0, 255), 3) # RED
            cv2.putText(color_img, f"STRUCTURAL (Circ: {circularity:.2f})", (x, max(20, y - 10)), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            cv_metrics["otsu_bbox"] = [x, y, x+w, y+h]
            cv_metrics["otsu_area"] = area_otsu
            cv_metrics["circularity"] = round(circularity, 3)

            # =================================================================
            # ENGINE 2: RYB Tissue Quantization (Inside the Bounding Box)
            # =================================================================
            print("-> Engine 2: Quantifying RYB Wound Tissue...")
            # Extract just the anomaly area
            roi_color = color_img[y:y+h, x:x+w]
            roi_hsv = cv2.cvtColor(roi_color, cv2.COLOR_BGR2HSV)
            
            # Red Mask (Granulation / Blood)
            r_mask1 = cv2.inRange(roi_hsv, np.array([0, 100, 50]), np.array([10, 255, 255]))
            r_mask2 = cv2.inRange(roi_hsv, np.array([170, 100, 50]), np.array([180, 255, 255]))
            red_pixels = cv2.countNonZero(r_mask1 + r_mask2)
            
            # Yellow Mask (Slough / Infection)
            y_mask = cv2.inRange(roi_hsv, np.array([15, 50, 50]), np.array([35, 255, 255]))
            yellow_pixels = cv2.countNonZero(y_mask)
            
            # Black Mask (Necrosis / Scab)
            b_mask = cv2.inRange(roi_hsv, np.array([0, 0, 0]), np.array([180, 255, 50]))
            black_pixels = cv2.countNonZero(b_mask)
            
            total_wound_pixels = red_pixels + yellow_pixels + black_pixels
            
            if total_wound_pixels > 0:
                cv_metrics["tissue_red_pct"] = round((red_pixels / total_wound_pixels) * 100, 1)
                cv_metrics["tissue_yellow_pct"] = round((yellow_pixels / total_wound_pixels) * 100, 1)
                cv_metrics["tissue_black_pct"] = round((black_pixels / total_wound_pixels) * 100, 1)

    # =================================================================
    # ENGINE 3: Diffuse Erythema/Inflammation (GREEN BOX)
    # =================================================================
    print("-> Engine 3: Mapping Diffuse Erythema (Inflammation)...")
    hsv_img = cv2.cvtColor(color_img, cv2.COLOR_BGR2HSV)
    
    mask1 = cv2.inRange(hsv_img, np.array([0, 120, 50]), np.array([10, 255, 255]))
    mask2 = cv2.inRange(hsv_img, np.array([170, 120, 50]), np.array([180, 255, 255]))
    red_mask = mask1 + mask2
    
    kernel = np.ones((5,5), np.uint8)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)
    
    contours_hsv, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if contours_hsv:
        largest_hsv = max(contours_hsv, key=cv2.contourArea)
        area_hsv = cv2.contourArea(largest_hsv)
        
        if 500 < area_hsv < (img_area * 0.8):
            x, y, w, h = cv2.boundingRect(largest_hsv)
            cv2.rectangle(color_img, (x, y), (x+w, y+h), (0, 255, 0), 3) # GREEN
            cv2.putText(color_img, "ERYTHEMA SPREAD", (x, min(color_img.shape[0] - 10, y + h + 25)), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            cv_metrics["hsv_bbox"] = [x, y, x+w, y+h]
            cv_metrics["hsv_area"] = area_hsv

    os.makedirs(os.path.dirname(annotated_path), exist_ok=True)
    cv2.imwrite(annotated_path, color_img)
    print("-> Biomarker extraction complete. Annotated image saved.")
    
    return cv_metrics