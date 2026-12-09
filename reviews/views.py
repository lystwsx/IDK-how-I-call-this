from django.db.models import F, Q, Prefetch
from django.shortcuts import get_object_or_404, render

from .forms import ReviewFilterForm
from .models import NotaAspecto, Review


def review_list(request):
    filter_form = ReviewFilterForm(request.GET or None)
    reviews = Review.objects.filter(is_published=True).select_related('category')

    if filter_form.is_valid():
        filters = filter_form.cleaned_data
        query = filters.get('q')
        if query:
            reviews = reviews.filter(
                Q(title__icontains=query)
                | Q(product_name__icontains=query)
                | Q(brand__icontains=query)
                | Q(model__icontains=query)
            )

        if filters.get('category'):
            reviews = reviews.filter(category=filters['category'])
        if filters.get('tag'):
            reviews = reviews.filter(tag=filters['tag'])
        if filters.get('created_after'):
            reviews = reviews.filter(created_at__date__gte=filters['created_after'])
        if filters.get('created_before'):
            reviews = reviews.filter(created_at__date__lte=filters['created_before'])

        aspect = filters.get('aspect')
        if aspect:
            rating_filters = {'ratings__aspect': aspect}
            if filters.get('score_min') is not None:
                rating_filters['ratings__score__gte'] = filters['score_min']
            if filters.get('score_max') is not None:
                rating_filters['ratings__score__lte'] = filters['score_max']
            reviews = reviews.filter(**rating_filters).distinct()

        if filters.get('sort') == 'edited':
            reviews = reviews.order_by(
                F('edited_at').desc(nulls_last=True),
                '-created_at',
            )
        else:
            reviews = reviews.order_by('-created_at')
    else:
        reviews = reviews.order_by('-created_at')

    return render(
        request,
        'reviews/list.html',
        {
            'filter_form': filter_form,
            'reviews': reviews,
            'filters_active': bool(request.GET),
        },
    )


def review_detail(request, pk):
    review = get_object_or_404(
        Review.objects.filter(is_published=True)
        .select_related('category')
        .prefetch_related(
            Prefetch(
                'ratings',
                queryset=NotaAspecto.objects.select_related('aspect'),
            )
        ),
        pk=pk,
    )
    return render(request, 'reviews/detail.html', {'review': review})
