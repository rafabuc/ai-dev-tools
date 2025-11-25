from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Todo

# List all TODOs
class TodoListView(ListView):
    model = Todo
    template_name = 'todo_app/todo_list.html'
    context_object_name = 'todos'
    
    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset

# Create new TODO
class TodoCreateView(CreateView):
    model = Todo
    template_name = 'todo_app/todo_form.html'
    fields = ['title', 'description', 'due_date', 'priority']
    success_url = reverse_lazy('todo_list')

# Update existing TODO
class TodoUpdateView(UpdateView):
    model = Todo
    template_name = 'todo_app/todo_form.html'
    fields = ['title', 'description', 'due_date', 'priority', 'status']
    success_url = reverse_lazy('todo_list')

# Delete TODO
class TodoDeleteView(DeleteView):
    model = Todo
    template_name = 'todo_app/todo_confirm_delete.html'
    success_url = reverse_lazy('todo_list')

# Mark TODO as resolved
def mark_resolved(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    todo.status = 'resolved'
    todo.save()
    return redirect('todo_list')