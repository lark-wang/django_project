from django.test import TestCase
from unittest.mock import patch
from django.urls import reverse
import datetime
from main_app.models import Patient, Provider, Order, CarePlan

class TestIntegration(TestCase):
    @patch("main_app.views.generate_careplan")
    def test_full_flow(self, mock_llm):
        mock_llm.return_value = "Care Plan Mock Test"

        form_data = {
            "first_name": "John",
            "last_name": "Doe",
            "patient_dob": datetime.date(1990, 1, 1),
            "mrn": "123456",
            "provider_name": "Smith",
            "provider_npi": "1234567890",
            "primary_diagnosis": "Diagnosis",
            "medication_name": "Medication",
            "additional_diagnoses": "",
            "medication_history": "",
            "patient_records_text": "Patient has fever and cough."
        }

        url = reverse("careplan_intake")
        response = self.client.post(url, form_data)
        
        # Test response
        self.assertEqual(response.status_code, 200)

        # Test DB creation
        self.assertEqual(Patient.objects.count(), 1)
        self.assertEqual(Provider.objects.count(), 1)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(CarePlan.objects.count(), 1)

        # Test careplan text matches 
        careplan = CarePlan.objects.first()
        self.assertEqual(careplan.generated_text, "Care Plan Mock Test")
