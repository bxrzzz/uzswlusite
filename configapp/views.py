import os

from django.http import FileResponse, Http404, StreamingHttpResponse
from django.shortcuts import get_object_or_404
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status, permissions, viewsets
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.views import APIView

from configapp.models import *
from configapp.serializers import *
from configapp.permissions import IsAdminOrReadOnly

LANG_MAP = {"uz": 1, "ru": 2, "en": 3}


class LanguageViewSet(viewsets.ModelViewSet):
    queryset = Language.objects.all()
    serializer_class = LanguageSerializer
    permission_classes = [IsAdminOrReadOnly]


class UniversityInfoViewSet(viewsets.ModelViewSet):
    queryset = UniversityInfo.objects.all()
    serializer_class = UniversityInfoSerializer
    permission_classes = [IsAdminOrReadOnly]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class SubCategoryViewSet(viewsets.ModelViewSet):
    queryset = SubCategory.objects.all()
    serializer_class = SubCategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class PageModelsAPIView(APIView):
    @swagger_auto_schema(
        operation_description="Barcha ota sahifalarni olish",
        responses={200: PageSerializer(many=True)}
    )
    def get(self, request):
        pages = PageModels.objects.filter(sub__isnull=True).order_by("position")
        return Response(PageSerializer(pages, many=True).data)

    @swagger_auto_schema(
        operation_description="Yangi sahifa yaratish (ota yoki child sahifa)",
        request_body=PageSerializer,
        responses={201: PageSerializer()}
    )
    def post(self, request):
        serializer = PageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PageDetailAPIView(APIView):

    def _get_lang_id(self, lang_code):
        return LANG_MAP.get(lang_code.lower())

    def _get_page_by_path(self, lang_id, path):
        segments = path.strip("/").split("/")
        current = None

        for slug in segments:
            page = PageModels.objects.filter(lang=lang_id, url=slug, sub=current).first()

            if not page:
                other_page = PageModels.objects.filter(url=slug).first()
                if other_page and other_page.translation_key:
                    page = PageModels.objects.filter(
                        translation_key=other_page.translation_key,
                        lang=lang_id,
                        sub=current
                    ).first()

            if not page:
                return None
            current = page.id
        return PageModels.objects.filter(id=current).first()

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'lang_code', openapi.IN_PATH,
                description="Til kodi (uz, ru, en)",
                type=openapi.TYPE_STRING,
                required=True
            )
        ],
        responses={200: PageSerializer()}
    )
    def get(self, request, lang_code, path=None):
        lang_id = self._get_lang_id(lang_code)
        if not lang_id:
            return Response({"error": "Til topilmadi!"}, status=status.HTTP_404_NOT_FOUND)

        if not path:
            pages = PageModels.objects.filter(lang=lang_id, sub__isnull=True).order_by("position")
            return Response(PageSerializer(pages, many=True).data)

        page = self._get_page_by_path(lang_id, path)
        if not page:
            return Response({"error": "Sahifa topilmadi"}, status=status.HTTP_404_NOT_FOUND)

        return Response(PageSerializer(page).data)

    @swagger_auto_schema(
        operation_description="Yangi sahifa (ota yoki child) yaratish",
        request_body=PageSerializer,
        responses={201: PageSerializer()}
    )
    def post(self, request, lang_code, path=None):
        lang_id = self._get_lang_id(lang_code)
        if not lang_id:
            return Response({"error": "Til topilmadi"}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data["lang"] = lang_id

        if path:
            parent = self._get_page_by_path(lang_id, path)
            if not parent:
                return Response({"error": "Ota sahifa topilmadi"}, status=status.HTTP_404_NOT_FOUND)
            data["sub"] = parent.id

        if "translation_of" in data:
            base = PageModels.objects.filter(id=data["translation_of"]).first()
            if base:
                data["translation_key"] = base.translation_key

        serializer = PageSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_description="Sahifani yangilash",
        request_body=PageSerializer,
        responses={200: PageSerializer()}
    )
    def put(self, request, lang_code, path):
        lang_id = self._get_lang_id(lang_code)
        if not lang_id:
            return Response({"error": "Til topilmadi"}, status=status.HTTP_404_NOT_FOUND)

        page = self._get_page_by_path(lang_id, path)
        if not page:
            return Response({"error": "Sahifa topilmadi"}, status=status.HTTP_404_NOT_FOUND)

        serializer = PageSerializer(page, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_description="Sahifani o‘chirish",
        responses={204: "Deleted successfully"}
    )
    def delete(self, request, lang_code, path):
        lang_id = self._get_lang_id(lang_code)
        if not lang_id:
            return Response({"error": "Til topilmadi"}, status=status.HTTP_404_NOT_FOUND)

        page = self._get_page_by_path(lang_id, path)
        if not page:
            return Response({"error": "Sahifa topilmadi"}, status=status.HTTP_404_NOT_FOUND)

        page.delete()
        return Response({"message": "Deleted successfully"}, status=status.HTTP_204_NO_CONTENT)


class VideoViewSet(viewsets.ModelViewSet):
    queryset = Video.objects.all().order_by('-created_at')
    serializer_class = VideoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def create(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({"error": "Faqat admin video yuklay oladi."}, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(uploaded_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ContentVideoAPIView(APIView):
    permission_classes = [IsAdminOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    @swagger_auto_schema(
        operation_description="Barcha videolarni olish",
        responses={200: ContentVideoSerializer(many=True)}
    )
    def get(self, request):
        videos = ContentVideo.objects.all().order_by('position')
        serializer = ContentVideoSerializer(videos, many=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description="Yangi video yuklash (faqat admin)",
        request_body=ContentVideoSerializer,
        responses={201: ContentVideoSerializer()}
    )
    def post(self, request):
        serializer = ContentVideoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(uploaded_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ContentVideoDetailAPIView(APIView):
    permission_classes = [IsAdminOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    def get_object(self, pk):
        return get_object_or_404(ContentVideo, pk=pk)

    @swagger_auto_schema(
        operation_description="Bitta videoni olish",
        responses={200: ContentVideoSerializer()}
    )
    def get(self, request, pk):
        video = self.get_object(pk)
        serializer = ContentVideoSerializer(video)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description="Videoni yangilash (faqat admin)",
        request_body=ContentVideoSerializer,
        responses={200: ContentVideoSerializer()}
    )
    def put(self, request, pk):
        video = self.get_object(pk)
        serializer = ContentVideoSerializer(video, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(uploaded_by=request.user)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_description="Videoni o‘chirish (faqat admin)",
        responses={204: "Deleted successfully"}
    )
    def delete(self, request, pk):
        video = self.get_object(pk)
        video.delete()
        return Response({"message": "Deleted successfully"}, status=status.HTTP_204_NO_CONTENT)


class ContentVideoStreamAPIView(APIView):

    permission_classes = [IsAdminOrReadOnly]

    def get(self, request, pk):
        video = get_object_or_404(ContentVideo, pk=pk)
        try:
            file_handle = video.file.open()
            response = StreamingHttpResponse(
                file_handle,
                content_type='video/mp4'
            )
            response['Content-Length'] = video.file.size
            response['Content-Disposition'] = f'inline; filename={video.file.name}'
            return response
        except Exception:
            raise Http404("Video topilmadi yoki oqimda xato.")
class ContentViewSet(viewsets.ModelViewSet):
    queryset = Content.objects.all()
    serializer_class = ContentSerializer
    permission_classes = [IsAdminOrReadOnly]


class ContentTextViewSet(viewsets.ModelViewSet):
    queryset = ContentText.objects.all()
    serializer_class = ContentTextSerializer
    permission_classes = [IsAdminOrReadOnly]


class ContentFileViewSet(viewsets.ModelViewSet):
    queryset = ContentFile.objects.all()
    serializer_class = ContentFileSerializer
    permission_classes = [IsAdminOrReadOnly]


class ContentImageViewSet(viewsets.ModelViewSet):
    queryset = ContentImage.objects.all()
    serializer_class = ContentImageSerializer
    permission_classes = [IsAdminOrReadOnly]
