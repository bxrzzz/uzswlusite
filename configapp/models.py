import uuid

from django.db import models
from django.utils.text import slugify
from django.conf import settings


class Base(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan vaqti")

    class Meta:
        abstract = True
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.__class__.__name__} (yaratilgan: {self.created_at.strftime('%Y-%m-%d %H:%M')})"


class UniversityInfo(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    logo = models.ImageField(upload_to="university/logos/", blank=True, null=True)
    established_year = models.PositiveIntegerField(blank=True, null=True)
    lang = models.ForeignKey('configapp.Language', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "University info"
        verbose_name_plural = "University infos"
        unique_together = ('lang',)

    def __str__(self):
        return f"{self.title} ({self.lang.title})"


class Category(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, blank=True, db_index=True)
    lang = models.ForeignKey('configapp.Language', on_delete=models.CASCADE)
    translation_key = models.CharField(max_length=100, null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('lang', 'slug')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        # agar translation_key bo'lmasa, default qilib slugning asosiy qismidan beramiz
        if not self.translation_key:
            # slug may be like "about-uz" but we only want base key (without lang suffix)
            self.translation_key = self.slug.rsplit('-', 1)[0]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.lang.title})"


class SubCategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="subcategories")
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, blank=True, db_index=True)
    lang = models.ForeignKey('configapp.Language', on_delete=models.CASCADE)
    translation_key = models.CharField(max_length=100, null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('lang', 'slug')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if not self.translation_key:
            self.translation_key = self.slug.rsplit('-', 1)[0]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.lang.title})"


def video_upload_to(instance, filename):
    # optional: organize by year/month
    return f"videos/{instance.created_at.year if instance.created_at else 'misc'}/{filename}"


class Video(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to=video_upload_to)
    lang = models.ForeignKey('configapp.Language', on_delete=models.CASCADE)
    uploaded_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f"{self.title} ({self.lang.title})"


class Language(Base):
    title = models.CharField(max_length=50, unique=True)


class PageModels(Base):
    icon = models.ImageField(upload_to="home/icons/", blank=True, null=True)
    title = models.CharField(max_length=255)
    lang = models.ForeignKey(Language, on_delete=models.CASCADE)
    sub = models.IntegerField(null=True, blank=True, default=None)
    url = models.SlugField(max_length=255, unique=True)
    position = models.IntegerField(default=None)
    dic = models.TextField(null=True, blank=True, default=None)

    translation_key = models.CharField(max_length=100, null=True, blank=True, db_index=True)

    def save(self, *args, **kwargs):
        if not self.translation_key:
            self.translation_key = str(uuid.uuid4())
        super().save(*args, **kwargs)

    class Meta:
        unique_together = ('lang', 'url')

    def __str__(self):
        return f"{self.title} ({self.lang.title})"


class Content(Base):
    page = models.ForeignKey(PageModels, on_delete=models.CASCADE, related_name="contents")
    title = models.CharField(max_length=255)

    def __str__(self):
        return self.title


class ContentText(Base):
    content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name="texts")
    title = models.TextField()
    position = models.IntegerField()
    sub = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} (pos: {self.position})"


class ContentFile(Base):
    title = models.CharField(max_length=255)
    file = models.FileField(default=None, upload_to='files/%Y/%m/%d')
    position = models.IntegerField()
    sub = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class ContentImage(Base):
    title = models.CharField(max_length=255)
    file = models.ImageField(default=None, upload_to='photo/%Y/%m/%d')
    position = models.IntegerField()
    sub = models.BooleanField(default=False)


class ContentVideo(Base):
    title = models.CharField(max_length=150, verbose_name="Video nomi")
    description = models.TextField(blank=True, null=True, verbose_name="Izoh")
    file = models.FileField(upload_to="videos/", verbose_name="Video fayl", blank=True, null=True)
    position = models.PositiveIntegerField(default=0, verbose_name="Tartib raqami")
    sub = models.BooleanField(default=False, verbose_name="Sub kategoriya mavjudmi")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True,related_name="uploaded_videos",verbose_name="Yuklagan foydalanuvchi")

    class Meta:
        ordering = ['position', '-created_at']
        verbose_name = "Kontent video"
        verbose_name_plural = "Kontent videolar"

    def __str__(self):
        return self.title