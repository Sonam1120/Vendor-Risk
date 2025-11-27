from rest_framework import serializers
from .models import *

class VendorRegisterSerializer(serializers.ModelSerializer):
    bank_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = Vendor
        fields = ["id", "bank_id", "company_name", "email", "category", "created_date"]
        read_only_fields = ["id", "created_date"]

    def validate_email(self, value):
        personal_domains = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com"}
        domain = value.split("@")[-1].lower()
        if domain in personal_domains:
            raise serializers.ValidationError("Use corporate email only.")
        return value

    def create(self, validated_data):
        bank = validated_data.pop("bank_id")
        return Vendor.objects.create(bank_id=bank, **validated_data)


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id","bank","category","question_text","question_type","validation_rules","risk_weight","version","created_at"]


class AnswerInputSerializer(serializers.Serializer):
    question_id = serializers.UUIDField()
    answer_value = serializers.CharField()
    question_version = serializers.IntegerField(required=False, allow_null=True)


class SubmissionCreateSerializer(serializers.Serializer):
    vendor_id = serializers.UUIDField()
    bank_id = serializers.UUIDField()
    status = serializers.CharField(default="DRAFT")
    answers = AnswerInputSerializer(many=True)

    def validate(self, data):
        vendor_id = data["vendor_id"]
        bank_id = data["bank_id"]
        from .models import Vendor
        try:
            vendor = Vendor.objects.get(id=vendor_id)
        except Vendor.DoesNotExist:
            raise serializers.ValidationError({"vendor_id":"Invalid vendor_id"})
        if str(vendor.bank_id.id) != str(bank_id):
            raise serializers.ValidationError({"vendor_id":"Vendor does not belong to provided bank_id"})
        return data


class SubmissionSerializer(serializers.ModelSerializer):
    answers = serializers.SerializerMethodField()

    class Meta:
        model = Submission
        fields = [
            "id",
            "vendor_id",
            "bank_id",
            "status",
            "submitted_at",
            "inherent_risk_score",
            "final_risk_score",
            "updated_at",
            "answers"
        ]

    def get_answers(self, obj):
        return [
            {
                "id": a.id,
                "question_id": a.question_id.id,
                "answer_value": a.answer_value,
                "question_version": a.question_version
            }
            for a in obj.answers.all()
        ]

class BankSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bank
        fields = "__all__"

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = "__all__"
