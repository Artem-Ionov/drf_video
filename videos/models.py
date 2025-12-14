from django.contrib.auth.models import User
from django.db import models


class Video(models.Model):

    name = models.CharField("Название", max_length=200)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Владелец")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    is_published = models.BooleanField("Опубликовано", default=False)
    total_likes = models.PositiveIntegerField("Количество лайков", default=0)

    class Meta:
        verbose_name = "Видео"
        verbose_name_plural = "Видео"

    def __str__(self) -> str:
        return self.name


class VideoFile(models.Model):
    class QualityChoices(models.TextChoices):
        HD = "HD", "720p"
        FHD = "FHD", "1080p"
        UHD = "UHD", "4K"

    video = models.ForeignKey(Video, on_delete=models.CASCADE, verbose_name="Видео")
    # Чтобы не заморачиваться с конкретными файлами при разработке, пока поставим blank
    file = models.FileField("Файл", upload_to="videos", blank=True)  
    quality = models.CharField(max_length=3, choices=QualityChoices.choices, default=QualityChoices.HD)

    class Meta:
        verbose_name = "Видеофайл"
        verbose_name_plural = "Видеофайлы"

    def __str__(self) -> str:   # N+1
        return f"{self.video.name} ({self.get_quality_display()})"


class Like(models.Model):
    video = models.ForeignKey(Video, on_delete=models.CASCADE, verbose_name="Видео")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор")

    class Meta:
        verbose_name = "Лайк"
        verbose_name_plural = "Лайки"
        constraints = [
            models.UniqueConstraint(fields=["video", "user"], name="unique_like")
        ]

    def __str__(self) -> str:
        return f"Лайк {self.user.username} на {self.video.name}"
