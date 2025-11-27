from django.http import JsonResponse
from .models import Bank

class TenantMiddleware:
    """
    Resolve tenant bank from X-Bank-ID header or ?bank_id query param
    Sets `request.tenant_bank` to Bank instance or None.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        bank_id = request.headers.get("X-Bank-ID") or request.GET.get("bank_id")
        request.tenant_bank = None
        if bank_id:
            try:
                request.tenant_bank = Bank.objects.only("id","name").get(id=bank_id)
            except Bank.DoesNotExist:
                return JsonResponse({"detail":"Invalid bank id"}, status=400)
        return self.get_response(request)
