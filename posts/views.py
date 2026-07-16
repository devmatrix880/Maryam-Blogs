from django.shortcuts import render, redirect
from .models import Post, Comment
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.contrib import messages

# Create your views here.
def home(request):
    posts= Post.objects.all()
    return render(request,'posts/home.html', {'posts': posts})
def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists. Please choose another username.")
            return redirect('register')

        User.objects.create_user(username=username, password=password)
        return redirect('home')

    return render(request, 'posts/register.html')
def login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(username=username, password=password)

        if user:
            auth_login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'posts/login.html')
def logout(request):
        auth_logout(request)
        return redirect('home')
@login_required
def create_post(request):
    if request.method == 'POST':
        title = request.POST['title']
        content = request.POST['content']
        comments = request.POST['comments']
        author = request.user
        image = request.FILES.get('image')

        Post.objects.create(
            title=title,
            comments=comments,
            content=content,
            author=author,
            image=image
        )

        return redirect('home')

    return render(request, 'posts/create_post.html')
def post_detail(request, id):
    post = get_object_or_404(Post, id=id)
    comments = Comment.objects.filter(post=post)

    return render(request, 'posts/post_detail.html', {
        'post': post,
        'comments': comments
    })
@login_required
def edit_post(request, id):
    post = get_object_or_404(Post, id=id)

    if post.author != request.user:
        messages.error(request, "You are not allowed to edit this post.")
        return redirect('home')

    if request.method == 'POST':
        title = request.POST['title']
        content = request.POST['content']
        comments = request.POST['comments']

        post.title = title
        post.content = content
        post.comments = comments

        post.save()

        return redirect('post_detail', id=post.id)

    return render(request, 'posts/edit_post.html', {'post': post})
@login_required
def delete_post(request, id):
    post = get_object_or_404(Post, id=id)

    if post.author != request.user:
        messages.error(request, "You are not allowed to delete this post.")
        return redirect('home')

    if request.method == 'POST':
        post.delete()
        return redirect('home')

    return render(request, 'posts/delete_post.html', {'post': post})
@login_required
def add_comment(request, id):
    post = get_object_or_404(Post, id=id)

    if request.method == 'POST':
        text = request.POST['text']

        Comment.objects.create(
            user=request.user,
            post=post,
            text=text
        )

    return redirect('post_detail', id=post.id)