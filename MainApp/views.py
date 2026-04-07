from django.shortcuts import render, redirect, get_object_or_404
from .forms import TopicForm, EntryForm
from .models import Topic, Entry
from django.contrib.auth.decorators import login_required
from django.http import Http404
# Create your views here.
def index(request):
    return render(request, 'MainApp/index.html')

@login_required
def topics(request):
    topics = Topic.objects.filter(owner=request.user).order_by('date_added')

    # A context is a dictionary in which the keys are names we'll use
    # in the template to access the data, and the values are the data
    # we need to send to the template. In this case, there's one key-value pair,
    # which contains the set of topics we'll display on the page.
    context = {'topics': topics}

    # When building a page that uses data, we pass the context variable
    # as well as the request object and the path to the template
    return render(request, 'MainApp/topics.html', context)

@login_required
def topic(request, topic_id):
    # just like we did in MyShell.py
    topic = Topic.objects.get(id=topic_id)
    # Make sure the topic belongs to the current user.

    if topic.owner != request.user:
        raise Http404
    
    # using the topic variable from above, we can use that to access all the entries from
    # the Entry table
    entries = Entry.objects.filter(topic=topic).order_by('-date_added')  # -date_added is descending order
    
    context = {'topic': topic, 'entries': entries}
    
    return render(request, 'MainApp/topic.html', context)

@login_required
def new_topic(request):
    if request.method != 'POST':
        # No data submitted; create a blank form (create an instance of TopicForm).
        # Because we included no arguments when instantiating TopicForm, Django
        # creates a blank form that the user can fill out.
        form = TopicForm()

    else:
        # POST data submitted; process data.
        # We make an instance of TopicForm and pass it the data entered by the user,
        # stored in request.POST.
        form = TopicForm(data=request.POST)

        # The is_valid() method checks that all required fields have been filled
        # in (all fields in a form are required by default) and that the data entered
        # matches the field types expected
        if form.is_valid():
            # write the data from the form to the database
            new_topic = form.save(commit=False)
            new_topic.owner = request.user
            new_topic.save()
            # redirect the user’s browser to the topics page
            return redirect('MainApp:topics')

    # Display a blank form using the new_topic.html template.
    context = {'form': form}
    return render(request, 'MainApp/new_topic.html', context)

@login_required
def new_entry(request, topic_id):
    # Get topic or return 404 if it doesn't exist
    topic = get_object_or_404(Topic, id=topic_id)

    if topic.owner != request.user:
        raise Http404
    
    if request.method != 'POST':
        # No data submitted; create a blank form
        form = EntryForm()
    else:
        # POST data submitted; process data
        form = EntryForm(data=request.POST)

        if form.is_valid():
            new_entry = form.save(commit=False)
            new_entry.topic = topic # link entry to topic
            new_entry.save()
            return redirect('MainApp:topic', topic_id=topic_id)
        
    # Display blank or invalid form
    context = {'form': form, 'topic': topic}
    return render(request, 'MainApp/new_entry.html', context)

@login_required
def edit_entry(request, entry_id):
    """Edit an existing entry."""
    entry = Entry.objects.get(id=entry_id)
    topic = entry.topic

    if topic.owner != request.user:
        raise Http404

    if request.method != 'POST':
        # This argument tells Django to create the form prefilled
        # with information from the existing entry object.
        form = EntryForm(instance=entry)
    else:
        # POST data submitted; process data.
        form = EntryForm(instance=entry, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('MainApp:topic', topic_id=topic.id)

    context = {'entry': entry, 'topic': topic, 'form': form}
    return render(request, 'MainApp/edit_entry.html', context)