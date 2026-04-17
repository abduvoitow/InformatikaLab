from rest_framework import generics, status
from rest_framework.response import Response
from .models import Adabiyot, Maruza, IshchiDastur, Masala, Test, ContactMessage
from .serializers import (
    AdabiyotSerializer,
    MaruzaSerializer,
    IshchiDasturSerializer,
    MasalaSerializer,
    TestListSerializer,
    TestDetailSerializer,
    ContactMessageSerializer,
)


class AdabiyotListAPIView(generics.ListAPIView):
    queryset = Adabiyot.objects.all().order_by('-uploaded_at')
    serializer_class = AdabiyotSerializer


class MaruzaListAPIView(generics.ListAPIView):
    queryset = Maruza.objects.all().order_by('-uploaded_at')
    serializer_class = MaruzaSerializer


class IshchiDasturListAPIView(generics.ListAPIView):
    queryset = IshchiDastur.objects.all().order_by('-uploaded_at')
    serializer_class = IshchiDasturSerializer


class MasalaListAPIView(generics.ListAPIView):
    queryset = Masala.objects.all().order_by('-uploaded_at')
    serializer_class = MasalaSerializer


class TestListAPIView(generics.ListAPIView):
    queryset = Test.objects.all().order_by('-created_at')
    serializer_class = TestListSerializer


class TestDetailAPIView(generics.RetrieveAPIView):
    queryset = Test.objects.all()
    serializer_class = TestDetailSerializer


class ContactCreateAPIView(generics.CreateAPIView):
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(
            {"message": "Xabaringiz muvaffaqiyatli yuborildi!"},
            status=status.HTTP_201_CREATED
        )
