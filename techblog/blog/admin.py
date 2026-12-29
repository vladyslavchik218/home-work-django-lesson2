from django.contrib import admin
from django.http import HttpResponse
from .models import Tag, Article


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'color']
    search_fields = ['name']


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'views', 'likes', 'is_featured', 'published_at']
    list_filter = ['is_featured', 'published_at', 'author', 'tags']
    search_fields = ['title', 'content']
    list_editable = ['is_featured']
    filter_horizontal = ['tags']  # Зручний виджет для ManyToMany
    readonly_fields = ['views', 'likes']  # Тільки для читання

    actions = ['mark_as_featured', 'reset_views', 'export_selected']

    def mark_as_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f'{updated} статей позначено як featured.')
    mark_as_featured.short_description = 'Позначити як featured'

    def reset_views(self, request, queryset):
        updated = queryset.update(views=0)
        self.message_user(request, f'Лічильник переглядів скинуто для {updated} статей.')
    reset_views.short_description = 'Скинути лічильник переглядів'

    def export_selected(self, request, queryset):
        import csv
        from io import StringIO

        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['Title', 'Author', 'Views', 'Likes', 'Featured', 'Published At'])

        for article in queryset:
            writer.writerow([
                article.title,
                article.author.username,
                article.views,
                article.likes,
                article.is_featured,
                article.published_at
            ])

        response = HttpResponse(output.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="articles_export.csv"'
        return response
    export_selected.short_description = 'Експортувати обрані статті'
