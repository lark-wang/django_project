from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages

from .duplicates import check_duplicate_patient, check_duplicate_provider, check_duplicate_order
from .forms import CarePlanIntakeForm
from .llm import generate_careplan
from .utils import extract_text_from_pdf
from .models import Patient, Provider, Order, CarePlan

import logging
logging.basicConfig(level=logging.INFO) 
logger = logging.getLogger(__name__)

# -------------------------
# Helper functions
# -------------------------

def handle_duplicates(cd, request):
    if check_duplicate_patient(cd["first_name"], cd["last_name"], cd["patient_dob"]):
        messages.warning(request, "Warning: Potential duplicate patient found.")

    if check_duplicate_provider(cd["provider_name"], cd["provider_npi"]):
        messages.warning(request, "Warning: Provider NPI already exists under a different name.")

    if check_duplicate_order(cd["mrn"], cd["provider_npi"], cd["medication_name"]):
        messages.warning(request, "Warning: This order appears to be a duplicate of a previous order.")


def get_or_create_provider(cd):
    provider, _ = Provider.objects.get_or_create(
        name=cd["provider_name"],
        npi=cd["provider_npi"]
    )
    return provider


def get_or_create_patient(cd):
    defaults = {
        "first_name": cd["first_name"],
        "last_name": cd["last_name"],
        "dob": cd["patient_dob"],
        "primary_diagnosis": cd["primary_diagnosis"],
        "additional_diagnoses": cd.get("additional_diagnoses", []),
        "medication_history": cd.get("medication_history", []),
    }

    patient, _ = Patient.objects.get_or_create(
        mrn=cd["mrn"],
        defaults=defaults
    )

    return patient


def create_order(cd, patient, provider, request):
    clinical_notes = cd.get("patient_records_text", "")

    order = Order(
        patient=patient,
        provider=provider,
        medication_name=cd["medication_name"],
        primary_diagnosis=cd["primary_diagnosis"],
        additional_diagnoses=cd.get("additional_diagnoses", []),
        medication_history=cd.get("medication_history", []),
        patient_records_text=clinical_notes
    )

    pdf_file = cd.get("patient_records_file") or None
    if pdf_file:
        order.patient_records_file = pdf_file
        try:
            extracted_text = extract_text_from_pdf(pdf_file)
            clinical_notes += "\n\n" + extracted_text
        except Exception as e:
            logger.warning(f"PDF extraction failed: {e}")
            messages.warning(request, "Warning: Uploaded PDF could not be read; only text input will be used.")

    order.save()
    return clinical_notes, order

# -------------------------
# VIEWS 
# -------------------------

def careplan_intake_view(request):
    
    try: 
        if request.method == "POST":
            form = CarePlanIntakeForm(request.POST, request.FILES)
            careplan_id = None

            if form.is_valid():

                cd = form.cleaned_data

                # Check for duplicates
                handle_duplicates(cd, request)

                # Form -> database
                provider = get_or_create_provider(cd)
                patient = get_or_create_patient(cd)
                clinical_notes, order = create_order(cd, patient, provider,request)
  
                try:
                    patient_info = {
                        "first_name": cd["first_name"],
                        "last_name": cd["last_name"],
                        "dob": cd["patient_dob"],
                        "mrn": cd["mrn"],
                        "primary_diagnosis": cd["primary_diagnosis"],
                        "additional_diagnoses": cd.get("additional_diagnoses", []),
                        "medication_name": cd["medication_name"],
                        "medication_history": cd.get("medication_history", []),
                    }

                    generated = generate_careplan(patient_info, clinical_notes)
                    careplan_obj = CarePlan.objects.create(order=order, generated_text=generated)
                    careplan_id = careplan_obj.id

                    return render(request, "main_app/careplan_form.html", {
                                "form": form,
                                "careplan_id": careplan_id,  
                            })


                except Exception as e:
                    logger.error(f"LLM generation failed: {e}")
                    messages.error(request, "Error generating care plan. Please try again later.")
                    return render(request, "main_app/careplan_form.html", {"form": form})

                
        else:
            form = CarePlanIntakeForm()

        return render(request, "main_app/careplan_form.html", {"form": form})
    
    except Exception as e:
        logger.error(f"Unexpected error in view: {e}", exc_info=True)
        messages.error(request, "An unexpected error occurred. Please try again later.")
        return render(request, "main_app/careplan_form.html", {"form": CarePlanIntakeForm()})
    
    
def download_careplan_view(request, careplan_id):
    try:
        careplan = CarePlan.objects.get(id=careplan_id)
        response = HttpResponse(careplan.generated_text, content_type="text/plain")
        response["Content-Disposition"] = f"attachment; filename=careplan_{careplan_id}.txt"
        return response
    except CarePlan.DoesNotExist:
        logger.warning(f"CarePlan with id {careplan_id} not found.")
        messages.error(request, "Care plan not found.")
        return redirect("careplan_intake")  
