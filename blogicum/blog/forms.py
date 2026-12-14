from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Post, Comment

User = get_user_model()


class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')

    def clean_email(self):
        email = self.cleaned_data['email']
        
        if email and User.objects.filter(email__iexact=email).exclude(
                pk=self.instance.pk).exists():
            raise forms.ValidationError(
                'Пользователь с такой почтой уже существует.')

        return email


class PostForm(forms.ModelForm):

    class Meta:
        model = Post
        fields = ('title', 'text', 'pub_date', 'location', 'category', 'image',
                  'is_draft')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pub_date'].required = False

        if not self.instance.pk:
            self.initial['pub_date'] = None

        def clean_pub_date(self):
            pub_date = self.cleaned_data['pub_date']

            if not self.instance._state.adding:
                old_date = self.instance.pub_date

                if pub_date is None:
                    return old_date

                if pub_date.replace(second=0, microsecond=0) == old_date.replace(
                    second=0, microsecond=0
                ):
                    return old_date

            now = timezone.now()

            if pub_date is None:
                return now

            if pub_date.replace(second=0, microsecond=0) == now.replace(
                second=0, microsecond=0
            ) and pub_date <= now:
                return now

            if pub_date < now:
                raise forms.ValidationError(
                    'Дата публикации не может быть в прошлом.'
                )

            return pub_date

class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ('text', )


# нельзя зарегистрироваться с одинаковой почтой
class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        fields = ('username', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Пользователь с такой почтой уже существует.')

        return email
