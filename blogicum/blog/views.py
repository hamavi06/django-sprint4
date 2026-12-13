from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ProfileForm, PostForm, CommentForm
from .models import Post, Category, Comment

User = get_user_model()


def get_published_posts():
    now = timezone.now()

    return Post.objects.filter(
        is_published=True,
        is_draft=False,
        pub_date__lte=now,
        category__is_published=True
    ).select_related(
        'category', 'author', 'location'
    ).annotate(
        comment_count=Count(
            'comments',
            filter=Q(comments__is_published=True)
        )
    ).order_by('-pub_date')


def get_visible_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author == request.user:
        return post
    return get_object_or_404(get_published_posts(), pk=post_id)


def paginate(request, posts):
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return page_obj


def index(request):
    post_list = get_published_posts()
    page_obj = paginate(request, post_list)
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def post_detail(request, post_id):
    post = get_visible_post(request, post_id)

    context = {
        'post': post,
        'form': CommentForm(),
        'comments': post.comments.filter(is_published=True)
    }

    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(Category,
                                 slug=category_slug,
                                 is_published=True)

    post_list = get_published_posts().filter(category=category)
    page_obj = paginate(request, post_list)
    context = {'category': category, 'page_obj': page_obj}
    return render(request, 'blog/category.html', context)


def profile(request, username):
    profile_user = get_object_or_404(
        User, username=username
    )

    if request.user == profile_user:
        posts = Post.objects.filter(
            author=profile_user
        ).annotate(
            comment_count=Count(
                'comments',
                filter=Q(comments__is_published=True)
            )
        ).order_by('-pub_date')
    else:
        posts = get_published_posts().filter(
            author=profile_user
        )

    context = {
        'profile': profile_user,
        'page_obj': paginate(request, posts)
    }

    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user
    )
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None
    )
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None,
        instance=post
    )

    if form.is_valid():
        if form.has_changed():
            post = form.save(commit=False)
            post.edited_at = timezone.now()
            post.save()

        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        post.delete()
        return redirect('blog:index')

    form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def add_comment(request, post_id):
    post = get_visible_post(request, post_id)
    form = CommentForm(request.POST if request.method == 'POST' else None)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)

    context = {
        'post': post,
        'form': form,
        'comments': post.comments.filter(is_published=True)
    }
    return render(request, 'blog/detail.html', context)


@login_required
def edit_comment(request, post_id, comment_id):
    post = get_visible_post(request, post_id)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    form = CommentForm(request.POST if request.method == 'POST' else None,
                       instance=comment)

    if form.is_valid():
        if form.has_changed():
            comment = form.save(commit=False)
            comment.edited_at = timezone.now()
            comment.save(update_fields=['text', 'edited_at'])

        return redirect('blog:post_detail', post_id=post_id)

    context = {'form': form, 'comment': comment}
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    post = get_visible_post(request, post_id)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/comment.html', {'comment': comment})


@login_required
@require_POST
def toggle_post_visibility(request, post_id):
    post = get_object_or_404(
        Post, pk=post_id, author=request.user
    )

    if post.is_published:
        post.is_draft = not post.is_draft
        post.save(update_fields=['is_draft'])

    return redirect('blog:post_detail', post_id=post_id)
