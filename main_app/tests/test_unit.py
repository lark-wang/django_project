from django.test import TestCase
import datetime
from main_app.models import Patient, Provider, Order, CarePlan
from main_app.duplicates import check_duplicate_patient, check_duplicate_provider, check_duplicate_order


class TestDuplicateLogic(TestCase):
    def setUp(self):
        self.patient = Patient.objects.create(
            first_name="John", last_name="Doe", dob=datetime.date(1990, 1, 1), mrn="012345", primary_diagnosis="Diagnosis"
        ) 
        self.provider = Provider.objects.create(name="Smith", npi="0123456789")
        self.order = Order.objects.create(
            patient=self.patient,
            provider=self.provider,
            medication_name="Medication",
            primary_diagnosis="Diagnosis"
        )

    def test_duplicate_patient_true(self):
        self.assertTrue(check_duplicate_patient("John", "Doe", datetime.date(1990, 1, 1)))

    def test_duplicate_patient_false(self):
        self.assertFalse(check_duplicate_patient("John", "Doe", datetime.date(1990, 1, 2)))

    def test_duplicate_provider_true(self):
        self.assertTrue(check_duplicate_provider("J. Smith", "0123456789"))
    
    def test_duplicate_provider_false(self):
        self.assertFalse(check_duplicate_provider("Smith", "0123456780"))

    def test_duplicate_order_true(self):
        self.assertTrue(check_duplicate_order("012345", "0123456789", "Medication"))
    
    def test_duplicate_order_false(self):
        self.assertFalse(check_duplicate_order("012340", "0123456789", "Medication"))




