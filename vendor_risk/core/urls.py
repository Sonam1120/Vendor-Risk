from django.urls import path
from .views import (
    VendorRegisterView, BankQuestionnaireView,
    SubmissionCreateView, BankSubmissionsListView,
    UpdateRiskRatingView, BankCreateAPI,QuestionCreateView
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView
)


urlpatterns = [

        # Login → Access + Refresh Token
    path("auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),

    # Refresh Token
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Verify Token (Optional)
    path("auth/verify/", TokenVerifyView.as_view(), name="token_verify"),

    path("banks/create/", BankCreateAPI.as_view(), name="bank-create"),
    path("questions/create/", QuestionCreateView.as_view()),
    path("vendors/register/", VendorRegisterView.as_view(), name="vendor-register"),
    path("banks/<uuid:bank_id>/questionnaire/", BankQuestionnaireView.as_view(), name="bank-questionnaire"),
    path("submissions/", SubmissionCreateView.as_view(), name="submission-create"),
    path("banks/<uuid:bank_id>/submissions/", BankSubmissionsListView.as_view(), name="bank-submissions"),
    path("submissions/<uuid:id>/risk-rating/", UpdateRiskRatingView.as_view(), name="update-risk"),
]
