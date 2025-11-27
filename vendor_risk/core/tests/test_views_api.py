from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from core.models import Bank, Vendor, Question

class APITests(APITestCase):

    def setUp(self):
        self.bank = Bank.objects.create(name="HDFC")
        self.vendor_data = {
            "bank_id": str(self.bank.id),
            "company_name": "Infosys",
            "email": "admin@infosys.com",
            "category": "IT"
        }

    def test_vendor_register(self):
        url = reverse("vendor-register")
        res = self.client.post(url, self.vendor_data, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_question_create(self):
        url = reverse("question-create")
        data = {
            "bank_id": str(self.bank.id),
            "category": "IT",
            "question_text": "Is data encrypted?",
            "question_type": "yes/no",
            "validation_rules": {"required": True},
            "risk_weight": 4,
            "version": 1
        }
        res = self.client.post(url, data, format="json")
        self.assertEqual(res.status_code, 201)

    def test_get_questionnaire(self):
        Question.objects.create(
            bank_id=self.bank,
            category="IT",
            question_text="Encrypted?",
            question_type="yes/no",
            validation_rules={"required": True},
            risk_weight=4,
            version=1
        )
        url = reverse("bank-questionnaire", kwargs={"bank_id": self.bank.id})
        res = self.client.get(url)
        self.assertEqual(res.status_code, 200)
        self.assertTrue(len(res.data) >= 1)
