from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet

from .models import Aspecto, Categoria, NotaAspecto, Review


class ReviewAdminForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get('is_published'):
            return cleaned_data

        for field in ('title', 'content', 'product_name', 'tag'):
            value = cleaned_data.get(field)
            if not value or not str(value).strip():
                self.add_error(field, 'Este campo é obrigatório para publicar a review.')

        if (
            cleaned_data.get('tag') == Review.Tag.AFTER_USE
            and not (cleaned_data.get('usage_period') or '').strip()
        ):
            self.add_error(
                'usage_period',
                'Informe o período de uso para uma review de longo prazo.',
            )

        return cleaned_data


class NotaAspectoInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        selected_aspects = set()
        valid_ratings = 0
        category_id = self.instance.category_id

        for form in self.forms:
            data = getattr(form, 'cleaned_data', {})
            if not data or data.get('DELETE'):
                continue

            aspect = data.get('aspect')
            if aspect is None:
                continue
            if category_id and aspect.category_id != category_id:
                raise ValidationError(
                    'Cada aspecto avaliado precisa pertencer à categoria da review.'
                )
            if aspect.pk in selected_aspects:
                raise ValidationError('Cada aspecto pode ser avaliado uma única vez.')

            selected_aspects.add(aspect.pk)
            valid_ratings += 1

        if self.instance.is_published and valid_ratings == 0:
            raise ValidationError('Adicione ao menos uma nota antes de publicar.')


class ReviewFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label='Buscar',
        widget=forms.TextInput(attrs={'placeholder': 'Título, produto, marca ou modelo'}),
    )
    category = forms.ModelChoiceField(
        queryset=Categoria.objects.order_by('name'),
        required=False,
        label='Categoria',
        empty_label='Todas as categorias',
    )
    tag = forms.ChoiceField(
        choices=[('', 'Todos os tipos'), *Review.Tag.choices],
        required=False,
        label='Tipo de review',
    )
    created_after = forms.DateField(
        required=False,
        label='Criada a partir de',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    created_before = forms.DateField(
        required=False,
        label='Criada até',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    aspect = forms.ModelChoiceField(
        queryset=Aspecto.objects.select_related('category').order_by(
            'category__name',
            'name',
        ),
        required=False,
        label='Aspecto',
        empty_label='Selecione um aspecto',
    )
    score_min = forms.DecimalField(
        required=False,
        label='Nota mínima',
        min_value=Decimal('0'),
        max_value=Decimal('10'),
        max_digits=3,
        decimal_places=1,
        widget=forms.NumberInput(attrs={'min': '0', 'max': '10', 'step': '0.1'}),
    )
    score_max = forms.DecimalField(
        required=False,
        label='Nota máxima',
        min_value=Decimal('0'),
        max_value=Decimal('10'),
        max_digits=3,
        decimal_places=1,
        widget=forms.NumberInput(attrs={'min': '0', 'max': '10', 'step': '0.1'}),
    )
    sort = forms.ChoiceField(
        choices=[
            ('created', 'Mais recentes'),
            ('edited', 'Editadas recentemente'),
        ],
        required=False,
        initial='created',
        label='Ordenar por',
    )

    def clean(self):
        cleaned_data = super().clean()
        score_min = cleaned_data.get('score_min')
        score_max = cleaned_data.get('score_max')

        if (score_min is not None or score_max is not None) and not cleaned_data.get('aspect'):
            self.add_error('aspect', 'Escolha um aspecto para filtrar por nota.')
        if score_min is not None and score_max is not None and score_min > score_max:
            self.add_error('score_max', 'A nota máxima precisa ser maior ou igual à mínima.')

        created_after = cleaned_data.get('created_after')
        created_before = cleaned_data.get('created_before')
        if created_after and created_before and created_after > created_before:
            self.add_error(
                'created_before',
                'A data final precisa ser igual ou posterior à data inicial.',
            )

        return cleaned_data
