from rest_framework import serializers
from configapp.models import *


# ---------------------- LANGUAGE ----------------------
class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = ['id', 'title']


# ---------------------- UNIVERSITY INFO ----------------------
class UniversityInfoSerializer(serializers.ModelSerializer):
    lang = serializers.PrimaryKeyRelatedField(queryset=Language.objects.all())

    class Meta:
        model = UniversityInfo
        fields = ['id', 'title', 'description', 'logo', 'established_year', 'lang', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


# ---------------------- CATEGORY ----------------------
class CategorySerializer(serializers.ModelSerializer):
    lang = serializers.PrimaryKeyRelatedField(queryset=Language.objects.all())
    translation_of = serializers.IntegerField(required=False, write_only=True)
    translations = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'title', 'slug', 'lang', 'translation_key', 'translation_of', 'translations', 'created_at']
        read_only_fields = ['translation_key', 'created_at']

    def get_translations(self, obj):
        if not obj.translation_key:
            return {}
        trans = Category.objects.filter(translation_key=obj.translation_key).exclude(id=obj.id)
        return {t.lang.title.lower(): t.id for t in trans}

    def create(self, validated_data):
        translation_of = validated_data.pop('translation_of', None)
        instance = Category(**validated_data)
        if translation_of:
            other = Category.objects.filter(id=translation_of).first()
            if other:
                instance.translation_key = other.translation_key or other.slug
        instance.save()
        return instance


# ---------------------- SUBCATEGORY ----------------------
class SubCategorySerializer(serializers.ModelSerializer):
    lang = serializers.PrimaryKeyRelatedField(queryset=Language.objects.all())
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    translation_of = serializers.IntegerField(required=False, write_only=True)
    translations = serializers.SerializerMethodField()

    class Meta:
        model = SubCategory
        fields = ['id', 'title', 'slug', 'category', 'lang', 'translation_key', 'translation_of', 'translations',
                  'created_at']
        read_only_fields = ['translation_key', 'created_at']

    def get_translations(self, obj):
        if not obj.translation_key:
            return {}
        trans = SubCategory.objects.filter(translation_key=obj.translation_key).exclude(id=obj.id)
        return {t.lang.title.lower(): t.id for t in trans}


# ---------------------- PAGE ----------------------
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
        if not obj.translation_key:
            return {}
        trans = PageModels.objects.filter(translation_key=obj.translation_key).exclude(id=obj.id)
        return {t.lang.title.lower(): t.url for t in trans}


# ---------------------- VIDEO ----------------------
class VideoSerializer(serializers.ModelSerializer):
    uploaded_by = serializers.SerializerMethodField()

    class Meta:
        model = Video
        fields = ['id', 'title', 'description', 'file', 'lang', 'uploaded_by', 'created_at']
        read_only_fields = ['uploaded_by', 'created_at']

    def get_uploaded_by(self, obj):
        return getattr(obj.uploaded_by, 'username', None)


# ---------------------- CONTENTS ----------------------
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
        fields = ['id', 'title', 'description', 'file', 'lang', 'uploaded_by', 'created_at']
        read_only_fields = ['uploaded_by', 'created_at']
