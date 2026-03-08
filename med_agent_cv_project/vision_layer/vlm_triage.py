import os
import json
from google import genai
from google.genai import types
from PIL import Image

def extract_clinical_text(cv_metrics):
    print("VLM translating Biomarker CV metrics and image into structured clinical JSON...")
    
    client = genai.Client()
    
    annotated_path = cv_metrics.get("annotated_path")
    if not annotated_path or not os.path.exists(annotated_path):
        return '{"error": "Annotated image not found."}'
        
    try:
        img = Image.open(annotated_path)
    except Exception as e:
        return f'{{"error": "Error opening image: {e}"}}'

    # Extract all the new hardcore CV metrics
    otsu_area = cv_metrics.get("otsu_area", 0)
    circularity = cv_metrics.get("circularity", 0.0)
    red_pct = cv_metrics.get("tissue_red_pct", 0)
    yellow_pct = cv_metrics.get("tissue_yellow_pct", 0)
    black_pct = cv_metrics.get("tissue_black_pct", 0)
    hsv_area = cv_metrics.get("hsv_area", 0)
    
    safe_path = annotated_path.replace('\\', '/')
    
    prompt = f"""
    You are an expert Dermatologist AI. Look at this annotated image. 
    The deterministic Computer Vision pipeline extracted the following biomarkers:
    
    1. STRUCTURAL GEOMETRY (Red Box): Area = {otsu_area} px. Circularity Index = {circularity} (1.0 is a perfect circle, lower is more jagged/irregular).
    2. WOUND BED QUANTIZATION: Granulation (Red) = {red_pct}%, Slough/Infection (Yellow) = {yellow_pct}%, Necrosis (Black) = {black_pct}%.
    3. ERYTHEMA SPREAD (Green Box): Inflamed Area = {hsv_area} px.
    
    Analyze the image and these strict mathematical metrics. Output ONLY a valid JSON object without markdown formatting blocks.
    
    {{
        "is_valid_medical_image": boolean,
        "image_domain": string (Must be "Pigmented Lesion", "Acute Wound", or "Inflammatory Dermatosis"),
        "anatomical_location": string (Identify the visible body part, e.g., "Dorsal Hand", "Upper Back", "Unknown"),
        "primary_anomaly": string (The suspected clinical condition),
        "morphology_tags": [ array of strings ] (e.g., ["plaque", "vesicle", "eschar", "erythema", "asymmetrical"]),
        "clinical_findings_summary": string (A concise 2-sentence summary of the visual and mathematical findings),
        "cv_metric_interpretation": string (Explain what the circularity or RYB percentages mean for this specific injury),
        "severity_level": string (Must be "Low", "Moderate", "Severe", or "Critical"),
        "recommended_triage_timeframe": string (e.g., "Immediate/ER", "Urgent - 24-48 hours", "Routine - 1-2 weeks"),
        "recommended_specialist_routing": string (Must be exactly "Oncology_Agent", "Wound_Care_Agent", or "Pathology_Agent"),
        "annotated_image_path": "{safe_path}"
    }}
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[prompt, img],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1 
            )
        )
        return response.text
    except Exception as e:
        return f'{{"error": "Error during Gemini generation: {str(e)}"}}'