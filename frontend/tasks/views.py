from django.shortcuts import render, redirect
from .forms import TaskCreateForm
# Create your views here.
from django.http import HttpResponse


def index(request):
    tasks = [
        {
            "id": 1,
            "title": "Study Django",
            "completed": False,
        },
        {
            "id": 2,
            "title": "Understand Docker Compose",
            "completed": True,
        },
    ]

    return render(
        request,
        'tasks/index.html',
        {'tasks': tasks}
    )

def create_task(request):
    if request.method == 'POST':
        form = TaskCreateForm(request.POST)

        if form.is_valid():
            title = form.cleaned_data['title']
            description = form.cleaned_data['description']

            print(title, description)

            return redirect('index')

    else:
        form = TaskCreateForm()

    return render(
        request,
        'tasks/create.html',
        {'form': form}
    )