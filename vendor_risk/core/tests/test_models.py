import uuid
from django.test import TestCase
from core.models import Bank, Vendor, Question, Submission, Answer

class ModelTests(TestCase):

    def setUp(self):
        self.bank = Bank.objects.create(name="Test Bank")
        self.vendor = Vendor.objects.create(
            bank_id=self.bank,
            company_name="TCS",
            email="hr@tcs.com",
            category="IT"
        )

    def test_bank_created(self):
        self.assertEqual(self.bank.name, "Test Bank")

    def test_vendor_belongs_to_bank(self):
        self.assertEqual(self.vendor.bank_id.id, self.bank.id)

    def test_question_model(self):
        q = Question.objects.create(
            bank_id=self.bank,
            category="IT",
            question_text="Is your system encrypted?",
            question_type="yes/no",
            validation_rules={"required": True},
            risk_weight=5,
            version=1
        )
        self.assertEqual(q.risk_weight, 5)

    def test_submission_model(self):
        sub = Submission.objects.create(
            vendor_id=self.vendor,
            bank_id=self.bank,
            status="SUBMITTED"
        )
        self.assertEqual(sub.vendor_id.id, self.vendor.id)

    def test_answer_model(self):
        q = Question.objects.create(
            bank_id=self.bank,
            category="IT",
            question_text="Is encrypted?",
            question_type="yes/no",
            validation_rules={"required": True},
            risk_weight=5,
            version=1
        )
        sub = Submission.objects.create(
            vendor_id=self.vendor,
            bank_id=self.bank,
            status="SUBMITTED"
        )
        ans = Answer.objects.create(
            submission_id=sub,
            question_id=q,
            answer_value="yes",
            question_version=1
        )
        self.assertEqual(ans.answer_value, "yes")
