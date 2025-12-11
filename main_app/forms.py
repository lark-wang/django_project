from django import forms
from django.core.exceptions import ValidationError
import re

class CarePlanIntakeForm(forms.Form):

    first_name = forms.CharField(max_length=50, label="Patient First Name")
    last_name = forms.CharField(max_length=50, label="Patient Last Name")
    patient_dob = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}), label="Patient DOB")
    mrn = forms.CharField(max_length=6, label="Patient MRN")

    provider_name = forms.CharField(max_length=100, label="Provider Name")
    provider_npi = forms.CharField(max_length=10, label="Provider NPI")

    primary_diagnosis = forms.CharField(max_length=10, label="Primary Diagnosis")
    medication_name = forms.CharField(max_length=100, label="Medication Name")

    additional_diagnoses = forms.CharField(required=False,
                                           widget=forms.Textarea(attrs={"rows": 1}), 
                                           label="Additional Diagnoses (comma-separated)")

    medication_history = forms.CharField(required=False,
                                         widget=forms.Textarea(attrs={"rows": 1}),
                                         label="Medication History (comma-separated)")

    patient_records_text = forms.CharField(required=False,
                                           widget=forms.Textarea(attrs={"rows": 3}),
                                           label="Patient Records (text)")
    
    patient_records_file = forms.FileField(required=False, label="Patient Records (PDF)",
                                          help_text="Upload a PDF of patient records")
    


    # -------------------------
    # VALIDATION  
    # -------------------------

    def clean_provider_npi(self):
        npi = self.cleaned_data["provider_npi"]
        if not re.fullmatch(r"\d{10}", npi):
            raise ValidationError("NPI must be exactly 10 digits.")
        return npi

    def clean_mrn(self):
        mrn = self.cleaned_data["mrn"]
        if not re.fullmatch(r"\d{6}", mrn):
            raise ValidationError("MRN must be exactly 6 digits.")
        return mrn
    
    def clean_patient_records_file(self):
        pdf = self.cleaned_data.get("patient_records_file")
        if pdf:
            if not pdf.name.lower().endswith(".pdf"):
                raise ValidationError("Uploaded file must be a PDF.")
        return pdf

    def clean_additional_diagnoses(self):
        data = self.cleaned_data.get("additional_diagnoses", "")
        return [d.strip() for d in data.split(",") if d.strip()]

    def clean_medication_history(self):
        data = self.cleaned_data.get("medication_history", "")
        return [m.strip() for m in data.split(",") if m.strip()]

    def clean(self):
        cleaned = super().clean()

        text = cleaned.get("patient_records_text")
        pdf = cleaned.get("patient_records_file")

        if not text and not pdf:
            raise ValidationError("Please provide patient records as text or PDF.")

        return cleaned
