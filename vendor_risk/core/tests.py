from django.test import TestCase


import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from core.models import Bank

@pytest.mark.django_db
def test_bank_create_and_vendor_register(client):
    bank = Bank.objects.create(name="TTest", branch="Main")
    url = "/api/vendors/register/"
    payload = {
        "bank_id": str(bank.id),
        "company_name": "Acme Ltd",
        "email": "hr@acme.com",
        "category": "IT"
    }
    client = APIClient()
    resp = client.post(url, payload, format="json")
    assert resp.status_code == 201
    assert resp.data["company_name"] == "Acme Ltd"
