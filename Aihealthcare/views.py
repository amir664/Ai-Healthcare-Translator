from django.shortcuts import render
import requests
import json
import time
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt



# AssemblyAI Config
ASSEMBLY_API_KEY = "8d31c8a7ce0c4964bb02ebd67c750465"
ASSEMBLY_BASE_URL = "https://api.assemblyai.com/v2"
assembly_headers = {"authorization": ASSEMBLY_API_KEY}


def health(request):
    return render(request, 'healthcare.html')




@csrf_exempt
def speech_to_text(request):
    """
    Convert speech -> text (English or any input language)
    """
    if request.method == "POST":
        try:
            audio_file = request.FILES.get("audio")
            langcode = request.POST.get("fromLang")
            
            if not audio_file or not langcode:
                return JsonResponse({"error": "No audio file provided"}, status=400)

            # Upload audio file
            upload_url = f"{ASSEMBLY_BASE_URL}/upload"
            response = requests.post(upload_url, headers=assembly_headers, data=audio_file)

            audio_url = response.json().get("upload_url")

            # Start transcription
            transcript_req = {"audio_url": audio_url, "speech_model": "universal","language_code": langcode ,
  'word_boost': [
    "hypertension", "hypotension", "tachycardia", "bradycardia", "myocardial infarction", 
    "cardiac arrest", "congestive heart failure", "arrhythmia", "angioplasty", "stent", 
    "echocardiogram", "electrocardiogram", "cholesterol", "atherosclerosis", "angiogram", 
    "pulmonary embolism", "deep vein thrombosis", "stroke", "ischemia", "transient ischemic attack", 
    "diabetes mellitus", "insulin", "glucose", "hemoglobin A1C", "neuropathy", "retinopathy", 
    "nephropathy", "metformin", "sulfonylurea", "GLP-1 agonist", "SGLT2 inhibitor", 
    "body mass index", "obesity", "gastric bypass", "laparoscopic surgery", "endoscopy", 
    "colonoscopy", "biopsy", "malignant", "benign", "oncology", "chemotherapy", "radiation therapy", 
    "immunotherapy", "carcinoma", "sarcoma", "leukemia", "lymphoma", "melanoma", 
    "Hodgkin lymphoma", "non-Hodgkin lymphoma", "bone marrow transplant", "dialysis", "hemodialysis", 
    "peritoneal dialysis", "renal failure", "chronic kidney disease", "glomerulonephritis", 
    "nephrologist", "hepatitis", "cirrhosis", "jaundice", "ascites", "liver transplant", 
    "pneumonia", "bronchitis", "asthma", "chronic obstructive pulmonary disease", "spirometry", 
    "oxygen saturation", "ventilator", "intubation", "tracheostomy", "pulmonology", "pleural effusion", 
    "tuberculosis", "meningitis", "encephalitis", "sepsis", "septic shock", "antibiotics", 
    "antiviral", "antifungal", "analgesic", "opioid", "nonsteroidal anti-inflammatory drug", 
    "acetaminophen", "ibuprofen", "morphine", "oxycodone", "hydrocodone", "anesthesia", 
    "local anesthesia", "general anesthesia", "epidural", "spinal tap", "lumbar puncture", 
    "cerebrospinal fluid", "magnetic resonance imaging", "computed tomography", "ultrasound", 
    "X-ray", "positron emission tomography", "nuclear medicine"
  ],
  'boost_param': "high",
  } # detect doctor ki language
           
            response = requests.post(f"{ASSEMBLY_BASE_URL}/transcript",
                                     headers=assembly_headers,
                                     json=transcript_req)
            print(response.json())

            transcript_id = response.json()["id"]

            # Poll for result
            polling_endpoint = f"{ASSEMBLY_BASE_URL}/transcript/{transcript_id}"
            while True:
                result = requests.get(polling_endpoint, headers=assembly_headers).json()
                if result['status'] == 'completed':
                    return JsonResponse({"transcript": result['text']})
                elif result['status'] == 'error':
                    return JsonResponse({"error": result['error']}, status=500)
                time.sleep(3)

        except Exception as e:
            print("Error in speech_to_text:", str(e))
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=405)








