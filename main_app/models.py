from django.db import models
from django.core.validators import RegexValidator
"""
Define models for provider, patient, order, care plan
"""

class Provider(models.Model):
    name = models.CharField(max_length=100)

    npi = models.CharField(
        max_length=10,
        unique=True,
        validators=[RegexValidator(r'^\d{10}$', 'NPI must be 10 digits')],
    )

    def __str__(self):
        return f"{self.name} (NPI {self.npi})"


class Patient(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    dob = models.DateField()
    
    mrn = models.CharField(
        max_length=6,
        unique=True,
        validators=[RegexValidator(r'^\d{6}$', 'MRN must be 6 digits')],
    )

    primary_diagnosis = models.CharField(max_length=20)  
    additional_diagnoses = models.JSONField(default=list)  
    medication_history = models.JSONField(default=list)   

    def __str__(self):
        return f"{self.first_name} {self.last_name} (MRN {self.mrn})"

class Order(models.Model):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="orders"
    )
    provider = models.ForeignKey(
        Provider,
        on_delete=models.PROTECT
    )

    medication_name = models.CharField(max_length=100)

    primary_diagnosis = models.CharField(max_length=10)  
    additional_diagnoses = models.JSONField(default=list) 
    medication_history = models.JSONField(default=list)   

    patient_records_text = models.TextField(blank=True)
    patient_records_file = models.FileField(upload_to="records/", blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order for {self.patient} — {self.medication_name}"


class CarePlan(models.Model):

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='careplan')

    generated_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Care Plan for {self.order.patient.first_name} {self.order.patient.last_name} - {self.order.medication_name}"
    

    

