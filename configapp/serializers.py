from rest_framework import serializers

from configapp.models import *


class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = "__all__"


class PageChildSerializer(serializers.ModelSerializer):
    class Meta:
        model = PageModels
        fields = ['id', 'title', 'url', 'position', 'sub']


class PageSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    translations = serializers.SerializerMethodField()

    class Meta:
        model = PageModels
        fields = ['id', 'title', 'lang', 'sub', 'url', 'position', 'dic', 'children', 'translations']

    def get_children(self, obj):
        children = PageModels.objects.filter(sub=obj.id).order_by('position')
        return PageSerializer(children, many=True).data

    def get_translations(self, obj):
        """ Shu sahifaning boshqa tillardagi tarjimalarini qaytaradi """
        if not obj.translation_key:
            return {}
        translations = PageModels.objects.filter(translation_key=obj.translation_key).exclude(id=obj.id)
        return {t.lang.title.lower(): t.url for t in translations}


class ContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Content
        fields = "__all__"


class ContentTextSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentText
        fields = "__all__"


class ContentFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentFile
        fields = "__all__"


class ContentImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentImage
        fields = "__all__"


class ContentVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentVideo
        fields = "__all__"
