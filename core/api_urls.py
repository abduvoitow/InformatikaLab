from django.urls import path
from . import api_views

urlpatterns = [
    path('adabiyotlar/', api_views.AdabiyotListAPIView.as_view(), name='api-adabiyotlar'),
    path('maruzalar/', api_views.MaruzaListAPIView.as_view(), name='api-maruzalar'),
    path('ishchi-dastur/', api_views.IshchiDasturListAPIView.as_view(), name='api-ishchi-dastur'),
    path('masalalar/', api_views.MasalaListAPIView.as_view(), name='api-masalalar'),
    path('testlar/', api_views.TestListAPIView.as_view(), name='api-testlar'),
    path('testlar/<int:pk>/', api_views.TestDetailAPIView.as_view(), name='api-test-detail'),
    path('contact/', api_views.ContactCreateAPIView.as_view(), name='api-contact'),
]
