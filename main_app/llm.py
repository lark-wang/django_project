from google import genai
from django.conf import settings

def generate_careplan(patient_info: dict, clinical_notes: str, model: str = "gemini-2.5-flash") -> str:
    """
    Generates a care plan using Google Gemini.
    """

    client = genai.Client(api_key=settings.GENAI_API_KEY)

    prompt = f"""
        You are a medical care planning assistant.
        Generate a care plan for the following patient:

        Patient: {patient_info['first_name']} {patient_info['last_name']}
        DOB: {patient_info['dob']}
        MRN: {patient_info['mrn']}
        Primary Diagnosis: {patient_info['primary_diagnosis']}
        Additional Diagnoses: {patient_info.get('additional_diagnoses', [])}
        Medication: {patient_info['medication_name']}
        Medication History: {patient_info.get('medication_history', [])}

        Clinical Notes / Records:
        {clinical_notes}

        Please format the care plan with the following sections:
        1. Problem List
        2. Goals
        3. Recommendations
        4. Monitoring Plan
        """
    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    return response.text


    
