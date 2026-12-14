from django.contrib import admin
from .models import Category, Location, Post, Comment
from django.utils import timezone


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'slug', 'is_published')
    list_editable = ('is_published', )
    list_display_links = ('id', 'title')
    list_filter = ('is_published', )
    search_fields = ('title', 'description')
    list_per_page = 10

    actions = ('hide_categories', 'publish_categories')

    @admin.action(description='Скрыть выбранные категории',
                  permissions=['change'])
    def hide_categories(self, request, queryset):
        queryset.update(is_published=False)

    @admin.action(description='Восстановить выбранные категории',
                  permissions=['change'])
    def publish_categories(self, request, queryset):
        queryset.update(is_published=True)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_published')
    list_editable = ('is_published', )
    list_editable = ('is_published', )
    list_display_links = ('id', 'name')
    list_filter = ('is_published', )
    search_fields = ('name', )
    list_per_page = 10

    actions = ('hide_locations', 'publish_locations')

    @admin.action(description='Скрыть выбранные местоположения',
                  permissions=['change'])
    def hide_locations(self, request, queryset):
        queryset.update(is_published=False)

    @admin.action(description='Восстановить выбранные местоположения',
                  permissions=['change'])
    def publish_locations(self, request, queryset):
        queryset.update(is_published=True)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'author',
        'category',
        'pub_date',
        'allowed_by_admin',
        'is_published',
        'is_draft',
    )
    list_editable = ('is_published', 'is_draft',)
    list_display_links = ('id', 'title')
    list_filter = ('is_published', 'is_draft', 'category')
    search_fields = ('title', 'text', 'author__username')
    list_per_page = 10
    ordering = ('-pub_date', )
    actions = ('hide_posts', 'publish_posts')

    @admin.action(description='Снять выбранные публикации с публикации',
                  permissions=['change'])
    def hide_posts(self, request, queryset):
        queryset.update(is_published=False)

    @admin.action(description='Восстановить выбранные публикации',
                  permissions=['change'])
    def publish_posts(self, request, queryset):
        queryset.update(is_published=True)

    @admin.display(boolean=True, description='Разрешено админом')
    def allowed_by_admin(self, obj):
        return obj.is_published

    @admin.display(boolean=True, description='Опубликовано')
    def publication_status(self, obj):
        return (obj.is_published and not obj.is_draft
                and obj.pub_date <= timezone.now() and obj.category is not None
                and obj.category.is_published)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'author', 'post', 'created_at',
                    'is_published')
    list_editable = ('is_published', )
    list_display_links = ('id', 'text')
    search_fields = ('text', 'author__username', 'post__title')
    list_filter = ('created_at', 'is_published')
    list_per_page = 10
    ordering = ('-created_at', )

    actions = ('hide_comments', 'publish_comments')

    @admin.action(description='Скрыть выбранные комментарии',
                  permissions=['change'])
    def hide_comments(self, request, queryset):
        queryset.update(is_published=False)

    @admin.action(description='Восстановить выбранные комментарии',
                  permissions=['change'])
    def publish_comments(self, request, queryset):
        queryset.update(is_published=True)
