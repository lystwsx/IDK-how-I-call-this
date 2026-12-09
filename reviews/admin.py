from django.contrib import admin
from django.utils import timezone

from .forms import NotaAspectoInlineFormSet, ReviewAdminForm
from .models import Aspecto, Categoria, NotaAspecto, Review


class SuperuserOnlyAdmin(admin.ModelAdmin):
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(Categoria)
class CategoriaAdmin(SuperuserOnlyAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Aspecto)
class AspectoAdmin(SuperuserOnlyAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name', 'category__name')


class NotaAspectoInline(admin.TabularInline):
    model = NotaAspecto
    formset = NotaAspectoInlineFormSet
    extra = 1


@admin.register(Review)
class ReviewAdmin(SuperuserOnlyAdmin):
    form = ReviewAdminForm
    inlines = (NotaAspectoInline,)
    list_display = ('title', 'product_name', 'category', 'tag', 'is_published', 'created_at')
    list_filter = ('category', 'tag', 'is_published')
    search_fields = ('title', 'product_name', 'brand', 'model')
    readonly_fields = ('created_at', 'edited_at')
    fieldsets = (
        ('Produto e categoria', {'fields': ('category', 'product_name', 'brand', 'model')}),
        ('Review', {'fields': ('title', 'content', 'tag', 'usage_period')}),
        ('Publicação', {'fields': ('is_published',)}),
        ('Datas', {'fields': ('created_at', 'edited_at')}),
    )

    def save_model(self, request, obj, form, change):
        if change:
            obj.edited_at = timezone.now()
        super().save_model(request, obj, form, change)
