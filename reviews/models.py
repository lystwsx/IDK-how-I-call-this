from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q


class Categoria(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'categoria'
        verbose_name_plural = 'categorias'

    def __str__(self):
        return self.name


class Aspecto(models.Model):
    category = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='aspects',
        verbose_name='categoria',
    )
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['category__name', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['category', 'name'],
                name='unique_aspect_per_category',
            )
        ]
        verbose_name = 'aspecto'
        verbose_name_plural = 'aspectos'

    def __str__(self):
        return f'{self.category}: {self.name}'


class Review(models.Model):
    class Tag(models.TextChoices):
        FIRST_IMPRESSION = 'first_impression', 'Primeira impressão'
        COMPLETE = 'complete', 'Review completo'
        AFTER_USE = 'after_use', 'Review após período de uso'

    title = models.CharField(max_length=200, blank=True)
    content = models.TextField(blank=True, verbose_name='texto da review')
    product_name = models.CharField(max_length=160, blank=True, verbose_name='produto')
    brand = models.CharField(max_length=100, blank=True, verbose_name='marca')
    model = models.CharField(max_length=100, blank=True, verbose_name='modelo')
    category = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='reviews',
        verbose_name='categoria',
    )
    tag = models.CharField(
        max_length=20,
        choices=Tag.choices,
        blank=True,
        verbose_name='tipo de review',
    )
    usage_period = models.CharField(
        max_length=80,
        blank=True,
        verbose_name='período de uso',
    )
    is_published = models.BooleanField(default=False, verbose_name='publicada')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='criada em')
    edited_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='editada em',
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'review'
        verbose_name_plural = 'reviews'

    def __str__(self):
        return self.title or f'Review de {self.product_name or "produto sem nome"}'


class NotaAspecto(models.Model):
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='ratings',
        verbose_name='review',
    )
    aspect = models.ForeignKey(
        Aspecto,
        on_delete=models.PROTECT,
        related_name='ratings',
        verbose_name='aspecto',
    )
    score = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        verbose_name='nota',
    )

    class Meta:
        ordering = ['aspect__name']
        constraints = [
            models.UniqueConstraint(
                fields=['review', 'aspect'],
                name='unique_review_aspect_rating',
            ),
            models.CheckConstraint(
                condition=Q(score__gte=0) & Q(score__lte=10),
                name='rating_score_between_0_and_10',
            ),
        ]
        verbose_name = 'nota por aspecto'
        verbose_name_plural = 'notas por aspecto'

    def __str__(self):
        return f'{self.aspect}: {self.score}'
