from .models import Patient, Provider, Order

def check_duplicate_patient(first_name, last_name, dob):
    """
    Warn if a patient with the same first name, last name, and DOB already exists.
    """
    return Patient.objects.filter(
        first_name__iexact=first_name.strip(),
        last_name__iexact=last_name.strip(),
        dob=dob 
        ).exists()


def check_duplicate_provider(provider_name, npi):
    """
    Warn if a provider NPI exists under a different name.
    """
    return Provider.objects.filter(npi=npi).exclude(
        name__iexact=provider_name.strip()
    ).exists()


def check_duplicate_order(patient_mrn, provider_npi, medication_name):
    """
    Warn if an order already exists for the given patient, provider, and medication.
    """
    return Order.objects.filter(
        patient__mrn=patient_mrn,
        provider__npi=provider_npi,
        medication_name__iexact=medication_name.strip()
    ).exists()
