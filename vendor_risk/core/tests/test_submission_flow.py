from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from core.models import Bank, Vendor, Question

class SubmissionFlowTests(APITestCase):

    def setUp(self):
        self.bank = Bank.objects.create(name="ICICI")
        self.vendor = Vendor.objects.create(
            bank_id=self.bank,
            company_name="Wipro",
            email="hr@wipro.com",
            category="IT"
        )
        self.question = Question.objects.create(
            bank_id=self.bank,
            category="IT",
            question_text="Do you encrypt data?",
            question_type="yes/no",
            validation_rules={"required": True},
            risk_weight=5,
            version=1
        )

    def test_submission_create(self):
        url = reverse("submission-create")
        data = {
            "vendor_id": str(self.vendor.id),
            "bank_id": str(self.bank.id),
            "status": "SUBMITTED",
            "answers": [
                {
                    "question_id": str(self.question.id),
                    "answer_value": "yes"
                }
            ]
        }
        res = self.client.post(url, data, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertIn("inherent_risk_score", res.data)
