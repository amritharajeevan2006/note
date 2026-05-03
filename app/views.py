
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Note


def index(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'index.html', {'error': 'Invalid Credentials'})
    return render(request, 'index.html')


def register(request):
    if request.method == "POST":
        User.objects.create_user(
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )
        return redirect('index')
    return render(request, 'register.html')


def logout_view(request):
    logout(request)
    return redirect('index')


# ➕ ADD NOTE PAGE
@login_required
def dashboard(request):
    if request.method == "POST":
        Note.objects.create(
            user=request.user,
            title=request.POST.get("title"),
            content=request.POST.get("content")
        )
        return redirect('notes')

    return render(request, 'dashboard.html')


# 📒 NOTES PAGE
@login_required
def notes_page(request):
    notes = Note.objects.filter(user=request.user)

    # SEARCH
    query = request.GET.get('q')
    if query:
        notes = notes.filter(Q(title__icontains=query) | Q(content__icontains=query))

    # SORT
    sort = request.GET.get('sort')
    if sort == 'old':
        notes = notes.order_by('created_at')
    else:
        notes = notes.order_by('-created_at')

    # UPDATE
    if request.method == "POST" and request.POST.get("action") == "update":
        note = get_object_or_404(Note, id=request.POST.get("id"))
        note.title = request.POST.get("title")
        note.content = request.POST.get("content")
        note.save()
        return redirect('notes')

    # DELETE
    if request.method == "POST" and request.POST.get("action") == "delete":
        note = get_object_or_404(Note, id=request.POST.get("id"))
        note.delete()
        return redirect('notes')

    return render(request, 'notes.html', {'notes': notes})