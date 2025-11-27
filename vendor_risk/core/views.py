from rest_framework.views import APIView
from rest_framework.response import Response
from django.core.cache import cache
from django.db import transaction
from django.shortcuts import get_object_or_404
from .models import Bank, Vendor, Question, Submission, Answer
from .serializers import (
    VendorRegisterSerializer, QuestionSerializer,
    SubmissionCreateSerializer, SubmissionSerializer, BankSerializer
)
from .risk_engine import calculate_inherent_risk, apply_conditional_adjustments, trend_for_vendor
from rest_framework import status, permissions, authentication
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.pagination import PageNumberPagination

class AuthenticatedAPIView(APIView):
    authentication_classes = [authentication.TokenAuthentication]  # or JWT if using JWT
    permission_classes = [permissions.IsAuthenticated]

class BankCreateAPI(APIView):
    """
    Create a new Bank
    POST /api/banks/create/
    """

    def post(self, request):
        serializer = BankSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        bank = serializer.save()
        return Response(
                
                 serializer.data,               
                 status=status.HTTP_201_CREATED
            )
        


# ---------- Use Case 1: Vendor registration ---------
class VendorRegisterView(APIView):
    permission_classes = [permissions.AllowAny]  

    def post(self, request):
        serializer = VendorRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        bank_id = serializer.validated_data.pop("bank_id")
        # ensure bank exists (tenant isolation)
        bank = get_object_or_404(Bank, id=bank_id)
        # create vendor scoped to bank (use bank instance in FK field name)
        vendor = Vendor.objects.create(bank_id=bank, **serializer.validated_data)
        out = VendorRegisterSerializer(vendor).data
        return Response(out, status=status.HTTP_201_CREATED)


class StandardPagination(PageNumberPagination):
    page_size = 10                # default per page
    page_size_query_param = "page_size"
    max_page_size = 100


class BankQuestionnaireView(APIView):
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardPagination

    def get(self, request, bank_id):
        vendor_category = request.query_params.get("vendor_category")
        version = request.query_params.get("version")

        # Cache key
        cache_key = f"questionnaire:{bank_id}:{vendor_category or 'all'}:{version or 'latest'}"

        cached = cache.get(cache_key)
        if cached:
            return Response(cached)

        # Query questions
        qs = Question.objects.filter(
            bank_id=bank_id,
            status=True,
            is_delete=False
        )

        if vendor_category:
            qs = qs.filter(category=vendor_category)

        if version:
            qs = qs.filter(version=version)

        qs = qs.order_by("-id")    # DESCENDING ORDER

        # Pagination
        paginator = self.pagination_class()
        paginated_qs = paginator.paginate_queryset(qs, request)

        serializer = QuestionSerializer(paginated_qs, many=True)

        response_data = {
            "count": qs.count(),                
            # "current_page": paginator.page.number,
            # "total_pages": paginator.page.paginator.num_pages,
            "results": serializer.data
        }

        # Cache for 5 minutes
        cache.set(cache_key, response_data, timeout=300)

        return Response(response_data)


class SubmissionCreateView(APIView):
    permission_classes = [permissions.AllowAny]

    @transaction.atomic
    def post(self, request):
        s = SubmissionCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)

        vendor = Vendor.objects.get(id=s.validated_data["vendor_id"])
        bank = Bank.objects.get(id=s.validated_data["bank_id"])
        answers_in = s.validated_data["answers"]

        # Create submission (use correct FK names)
        submission = Submission.objects.create(
            vendor_id=vendor,     
            bank_id=bank,        
            status="DRAFT"
        )

        answer_objs = []
        for item in answers_in:

            q = Question.objects.get(
                id=item["question_id"],
                bank_id=bank     
            )

            ans = Answer.objects.create(
                submission_id=submission,  
                question_id=q,             
                answer_value=item["answer_value"],
                question_version=item.get("question_version") or q.version
            )

            answer_objs.append(ans)

        # Risk calculation
        inherent = calculate_inherent_risk(submission)
        inherent = apply_conditional_adjustments(inherent, submission)

        submission.inherent_risk_score = inherent
        submission.final_risk_score = inherent
        submission.status = s.validated_data.get("status", "SUBMITTED")
        submission.save()

        return Response(
            SubmissionSerializer(submission).data,
            status=status.HTTP_201_CREATED
        )


class BankSubmissionsListView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, bank_id):
        get_object_or_404(Bank, id=bank_id)

        qs = Submission.objects.filter(
            bank_id=bank_id
        ).select_related("vendor_id", "bank_id").prefetch_related("answers")

        return Response({
            "count": qs.count(),
            "results": SubmissionSerializer(qs, many=True).data
        })


class UpdateRiskRatingView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, id):
        sub = get_object_or_404(Submission, id=id)

        manual_score = request.data.get("final_risk_score")

        if manual_score is not None:
            sub.final_risk_score = float(manual_score)

        sub.status = "COMPLETED"
        sub.save()

        return Response({
            "id": str(sub.id),
            "final_risk_score": sub.final_risk_score
        }, status=200)



class QuestionCreateView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = QuestionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )




