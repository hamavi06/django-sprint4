from django.apps import AppConfig
from django.contrib.auth.signals import user_logged_out
from django.middleware.csrf import rotate_token


def rotate_csrf_on_logout(sender, request, **kwargs):
    rotate_token(request)


class BlogConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'blog'

    def ready(self):
        user_logged_out.connect(
            rotate_csrf_on_logout,
            dispatch_uid='blog.rotate_csrf_on_logout',
        )