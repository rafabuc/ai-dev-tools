from django.test import TestCase, Client
from django.urls import reverse, resolve
from django.utils import timezone
from datetime import timedelta
from .models import Todo
from .views import TodoListView, TodoCreateView, TodoUpdateView, TodoDeleteView, mark_resolved
from django.contrib import admin


# ============================================================================
# MODEL TESTS (22 tests)
# ============================================================================

class TodoModelTest(TestCase):
    
    def setUp(self):
        self.todo = Todo.objects.create(
            title="Test Todo",
            description="Test Description",
            due_date=timezone.now() + timedelta(days=1),
            status='pending',
            priority='high'
        )
    
    # Basic CRUD and Fields
    def test_create_todo_with_all_fields(self):
        """Test creating a TODO with all fields"""
        todo = Todo.objects.create(
            title="Complete Test",
            description="Full description",
            due_date=timezone.now() + timedelta(days=5),
            status='pending',
            priority='low'
        )
        self.assertEqual(todo.title, "Complete Test")
        self.assertEqual(todo.description, "Full description")
        self.assertIsNotNone(todo.due_date)
        self.assertEqual(todo.status, 'pending')
        self.assertEqual(todo.priority, 'low')
    
    def test_create_todo_with_required_fields_only(self):
        """Test creating a TODO with only required fields"""
        todo = Todo.objects.create(title="Minimal Todo")
        self.assertEqual(todo.title, "Minimal Todo")
        self.assertIsNone(todo.description)
        self.assertIsNone(todo.due_date)
    
    def test_todo_string_representation(self):
        """Test TODO string representation returns title"""
        self.assertEqual(str(self.todo), "Test Todo")
    
    def test_title_max_length_200(self):
        """Test title field max length is 200"""
        max_length = self.todo._meta.get_field('title').max_length
        self.assertEqual(max_length, 200)
    
    def test_description_can_be_blank(self):
        """Test description can be blank"""
        field = self.todo._meta.get_field('description')
        self.assertTrue(field.blank)
    
    def test_description_can_be_null(self):
        """Test description can be null"""
        field = self.todo._meta.get_field('description')
        self.assertTrue(field.null)
    
    def test_due_date_can_be_blank(self):
        """Test due_date can be blank"""
        field = self.todo._meta.get_field('due_date')
        self.assertTrue(field.blank)
    
    def test_due_date_can_be_null(self):
        """Test due_date can be null"""
        field = self.todo._meta.get_field('due_date')
        self.assertTrue(field.null)
    
    # Default Values
    def test_default_status_is_pending(self):
        """Test default status is 'pending'"""
        todo = Todo.objects.create(title="Default Status Test")
        self.assertEqual(todo.status, 'pending')
    
    def test_default_priority_is_medium(self):
        """Test default priority is 'medium'"""
        todo = Todo.objects.create(title="Default Priority Test")
        self.assertEqual(todo.priority, 'medium')
    
    def test_created_at_is_set_automatically(self):
        """Test created_at is set automatically"""
        self.assertIsNotNone(self.todo.created_at)
    
    def test_updated_at_is_set_automatically(self):
        """Test updated_at is set automatically"""
        self.assertIsNotNone(self.todo.updated_at)
    
    def test_updated_at_changes_on_save(self):
        """Test updated_at changes when TODO is saved"""
        old_updated_at = self.todo.updated_at
        # Wait a tiny bit and save
        import time
        time.sleep(0.01)
        self.todo.title = "Updated Title"
        self.todo.save()
        self.assertGreater(self.todo.updated_at, old_updated_at)
    
    # is_overdue() Method
    def test_is_overdue_returns_true_when_past_due_and_pending(self):
        """Test is_overdue returns True when due_date is past and status is pending"""
        todo = Todo.objects.create(
            title="Overdue Todo",
            due_date=timezone.now() - timedelta(days=1),
            status='pending'
        )
        self.assertTrue(todo.is_overdue())
    
    def test_is_overdue_returns_false_when_resolved(self):
        """Test is_overdue returns False when status is resolved"""
        todo = Todo.objects.create(
            title="Resolved Todo",
            due_date=timezone.now() - timedelta(days=1),
            status='resolved'
        )
        self.assertFalse(todo.is_overdue())
    
    def test_is_overdue_returns_false_when_no_due_date(self):
        """Test is_overdue returns False when no due_date is set"""
        todo = Todo.objects.create(
            title="No Due Date",
            status='pending'
        )
        self.assertFalse(todo.is_overdue())
    
    def test_is_overdue_returns_false_when_due_date_in_future(self):
        """Test is_overdue returns False when due_date is in future"""
        todo = Todo.objects.create(
            title="Future Todo",
            due_date=timezone.now() + timedelta(days=5),
            status='pending'
        )
        self.assertFalse(todo.is_overdue())
    
    # Choices and Ordering
    def test_status_choices_are_valid(self):
        """Test status choices are valid"""
        field = self.todo._meta.get_field('status')
        choices = [choice[0] for choice in field.choices]
        self.assertIn('pending', choices)
        self.assertIn('resolved', choices)
    
    def test_priority_choices_are_valid(self):
        """Test priority choices are valid"""
        field = self.todo._meta.get_field('priority')
        choices = [choice[0] for choice in field.choices]
        self.assertIn('low', choices)
        self.assertIn('medium', choices)
        self.assertIn('high', choices)
    
    def test_todos_ordered_by_created_at_descending(self):
        """Test TODOs are ordered by created_at descending (newest first)"""
        Todo.objects.all().delete()
        todo1 = Todo.objects.create(title="First")
        todo2 = Todo.objects.create(title="Second")
        todo3 = Todo.objects.create(title="Third")
        
        todos = Todo.objects.all()
        self.assertEqual(todos[0], todo3)
        self.assertEqual(todos[1], todo2)
        self.assertEqual(todos[2], todo1)
    
    def test_verbose_name_singular(self):
        """Test verbose name singular"""
        self.assertEqual(str(self.todo._meta.verbose_name), 'Todo')
    
    def test_verbose_name_plural(self):
        """Test verbose name plural"""
        self.assertEqual(str(self.todo._meta.verbose_name_plural), 'Todos')


# ============================================================================
# VIEW TESTS - TodoListView (9 tests)
# ============================================================================

class TodoListViewTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        self.url = reverse('todo_list')
        self.todo1 = Todo.objects.create(title="Todo 1", status='pending')
        self.todo2 = Todo.objects.create(title="Todo 2", status='resolved')
    
    def test_list_view_returns_200(self):
        """Test list view returns 200 status code"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
    
    def test_list_view_uses_correct_template(self):
        """Test list view uses correct template"""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todo_app/todo_list.html')
    
    def test_list_view_url_accessible_by_name(self):
        """Test list view URL is accessible by name"""
        response = self.client.get(reverse('todo_list'))
        self.assertEqual(response.status_code, 200)
    
    def test_list_view_displays_all_todos(self):
        """Test list view displays all TODOs"""
        response = self.client.get(self.url)
        self.assertContains(response, "Todo 1")
        self.assertContains(response, "Todo 2")
    
    def test_list_view_displays_empty_message_when_no_todos(self):
        """Test list view shows empty message when no TODOs exist"""
        Todo.objects.all().delete()
        response = self.client.get(self.url)
        self.assertContains(response, "No TODOs yet")
    
    def test_list_view_filter_by_pending_status(self):
        """Test filter by status='pending' shows only pending TODOs"""
        response = self.client.get(self.url + '?status=pending')
        self.assertContains(response, "Todo 1")
        self.assertNotContains(response, "Todo 2")
    
    def test_list_view_filter_by_resolved_status(self):
        """Test filter by status='resolved' shows only resolved TODOs"""
        response = self.client.get(self.url + '?status=resolved')
        self.assertNotContains(response, "Todo 1")
        self.assertContains(response, "Todo 2")
    
    def test_list_view_correct_context_object_name(self):
        """Test list view has correct context object name"""
        response = self.client.get(self.url)
        self.assertTrue('todos' in response.context)
    
    def test_list_view_ordering_newest_first(self):
        """Test list view shows newest TODOs first"""
        Todo.objects.all().delete()
        old_todo = Todo.objects.create(title="Old Todo")
        new_todo = Todo.objects.create(title="New Todo")
        
        response = self.client.get(self.url)
        todos = response.context['todos']
        self.assertEqual(todos[0], new_todo)
        self.assertEqual(todos[1], old_todo)


# ============================================================================
# VIEW TESTS - TodoCreateView (10 tests)
# ============================================================================

class TodoCreateViewTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        self.url = reverse('todo_create')
    
    def test_create_view_returns_200(self):
        """Test create view returns 200 status code"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
    
    def test_create_view_uses_correct_template(self):
        """Test create view uses correct template"""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todo_app/todo_form.html')
    
    def test_create_view_url_accessible_by_name(self):
        """Test create view URL is accessible by name"""
        response = self.client.get(reverse('todo_create'))
        self.assertEqual(response.status_code, 200)
    
    def test_create_view_has_correct_fields(self):
        """Test create view has correct fields"""
        response = self.client.get(self.url)
        form = response.context['form']
        self.assertIn('title', form.fields)
        self.assertIn('description', form.fields)
        self.assertIn('due_date', form.fields)
        self.assertIn('priority', form.fields)
    
    def test_create_todo_with_valid_data(self):
        """Test creating a TODO with valid data"""
        data = {
            'title': 'New Todo',
            'description': 'New Description',
            'priority': 'high'
        }
        response = self.client.post(self.url, data)
        self.assertEqual(Todo.objects.count(), 1)
        todo = Todo.objects.first()
        self.assertEqual(todo.title, 'New Todo')
    
    def test_create_todo_redirects_to_list_on_success(self):
        """Test redirect to todo_list after successful creation"""
        data = {'title': 'New Todo', 'priority': 'medium'}
        response = self.client.post(self.url, data)
        self.assertRedirects(response, reverse('todo_list'))
    
    def test_create_todo_without_title_fails(self):
        """Test cannot create TODO with empty title"""
        data = {'description': 'No title'}
        response = self.client.post(self.url, data)
        self.assertEqual(Todo.objects.count(), 0)
        self.assertEqual(response.status_code, 200)  # Form redisplays with errors
        
    '''
    def test_create_todo_without_description_succeeds(self):
        """Test can create TODO without description"""
        data = {'title': 'No Description Todo', 'priority': 'low'}
        response = self.client.post(self.url, data)
        self.assertEqual(Todo.objects.count(), 1)
        todo = Todo.objects.first()
        self.assertIsNone(todo.description)
    ''' 
    
    def test_create_todo_without_due_date_succeeds(self):
        """Test can create TODO without due_date"""
        data = {'title': 'No Due Date Todo', 'priority': 'medium'}
        response = self.client.post(self.url, data)
        self.assertEqual(Todo.objects.count(), 1)
        todo = Todo.objects.first()
        self.assertIsNone(todo.due_date)
    
    def test_create_todo_with_invalid_priority_fails(self):
        """Test cannot create TODO with invalid priority"""
        data = {'title': 'Invalid Priority', 'priority': 'invalid'}
        response = self.client.post(self.url, data)
        self.assertEqual(Todo.objects.count(), 0)


# ============================================================================
# VIEW TESTS - TodoUpdateView (13 tests)
# ============================================================================

class TodoUpdateViewTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        self.todo = Todo.objects.create(
            title="Original Title",
            description="Original Description",
            priority='medium',
            status='pending'
        )
        self.url = reverse('todo_update', kwargs={'pk': self.todo.pk})
    
    def test_update_view_returns_200(self):
        """Test update view returns 200 status code"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
    
    def test_update_view_uses_correct_template(self):
        """Test update view uses correct template"""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todo_app/todo_form.html')
    
    def test_update_view_url_accessible_by_name(self):
        """Test update view URL is accessible by name"""
        response = self.client.get(reverse('todo_update', kwargs={'pk': self.todo.pk}))
        self.assertEqual(response.status_code, 200)
    
    def test_update_view_has_correct_fields(self):
        """Test update view has correct fields"""
        response = self.client.get(self.url)
        form = response.context['form']
        self.assertIn('title', form.fields)
        self.assertIn('description', form.fields)
        self.assertIn('due_date', form.fields)
        self.assertIn('priority', form.fields)
    
    def test_update_view_includes_status_field(self):
        """Test update view includes status field"""
        response = self.client.get(self.url)
        form = response.context['form']
        self.assertIn('status', form.fields)
    
    def test_update_todo_with_valid_data(self):
        """Test updating TODO with valid data"""
        data = {
            'title': 'Updated Title',
            'description': 'Updated Description',
            'priority': 'high',
            'status': 'pending'
        }
        response = self.client.post(self.url, data)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Title')
    
    def test_update_todo_redirects_to_list_on_success(self):
        """Test redirect to todo_list after successful update"""
        data = {
            'title': 'Updated',
            'priority': 'high',
            'status': 'pending'
        }
        response = self.client.post(self.url, data)
        self.assertRedirects(response, reverse('todo_list'))
    
    def test_update_todo_changes_title(self):
        """Test updating TODO title"""
        data = {
            'title': 'New Title',
            'description': self.todo.description,
            'priority': self.todo.priority,
            'status': self.todo.status
        }
        self.client.post(self.url, data)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'New Title')
    
    def test_update_todo_changes_status_to_resolved(self):
        """Test changing status from pending to resolved"""
        data = {
            'title': self.todo.title,
            'priority': self.todo.priority,
            'status': 'resolved'
        }
        self.client.post(self.url, data)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.status, 'resolved')
    
    def test_update_todo_changes_priority(self):
        """Test changing priority"""
        data = {
            'title': self.todo.title,
            'priority': 'high',
            'status': self.todo.status
        }
        self.client.post(self.url, data)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.priority, 'high')
    
    def test_update_todo_changes_due_date(self):
        """Test changing due_date"""
        new_due_date = timezone.now() + timedelta(days=7)
        data = {
            'title': self.todo.title,
            'priority': self.todo.priority,
            'status': self.todo.status,
            'due_date': new_due_date.strftime('%Y-%m-%dT%H:%M')
        }
        self.client.post(self.url, data)
        self.todo.refresh_from_db()
        self.assertIsNotNone(self.todo.due_date)
    
    def test_update_todo_changes_description(self):
        """Test changing description"""
        data = {
            'title': self.todo.title,
            'description': 'Completely New Description',
            'priority': self.todo.priority,
            'status': self.todo.status
        }
        self.client.post(self.url, data)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.description, 'Completely New Description')
    
    def test_update_view_404_for_nonexistent_todo(self):
        """Test update view returns 404 for non-existent TODO"""
        url = reverse('todo_update', kwargs={'pk': 9999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


# ============================================================================
# VIEW TESTS - TodoDeleteView (7 tests)
# ============================================================================

class TodoDeleteViewTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        self.todo = Todo.objects.create(title="To Be Deleted")
        self.url = reverse('todo_delete', kwargs={'pk': self.todo.pk})
    
    def test_delete_view_returns_200(self):
        """Test delete view returns 200 status code"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
    
    def test_delete_view_uses_correct_template(self):
        """Test delete view uses correct template"""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todo_app/todo_confirm_delete.html')
    
    def test_delete_view_url_accessible_by_name(self):
        """Test delete view URL is accessible by name"""
        response = self.client.get(reverse('todo_delete', kwargs={'pk': self.todo.pk}))
        self.assertEqual(response.status_code, 200)
    
    def test_delete_view_shows_confirmation_page(self):
        """Test delete view shows confirmation page"""
        response = self.client.get(self.url)
        self.assertContains(response, "Are you sure")
        self.assertContains(response, self.todo.title)
    
    def test_delete_todo_removes_from_database(self):
        """Test TODO is actually removed from database after deletion"""
        self.assertEqual(Todo.objects.count(), 1)
        self.client.post(self.url)
        self.assertEqual(Todo.objects.count(), 0)
    
    def test_delete_todo_redirects_to_list_on_success(self):
        """Test redirect to todo_list after successful deletion"""
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse('todo_list'))
    
    def test_delete_view_404_for_nonexistent_todo(self):
        """Test delete view returns 404 for non-existent TODO"""
        url = reverse('todo_delete', kwargs={'pk': 9999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


# ============================================================================
# VIEW TESTS - mark_resolved Function (5 tests)
# ============================================================================

class MarkResolvedViewTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        self.todo = Todo.objects.create(title="Pending Todo", status='pending')
        self.url = reverse('todo_resolve', kwargs={'pk': self.todo.pk})
    
    def test_mark_resolved_changes_status_to_resolved(self):
        """Test mark resolved changes status to 'resolved'"""
        self.client.get(self.url)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.status, 'resolved')
    
    def test_mark_resolved_redirects_to_list(self):
        """Test redirect to todo_list after marking resolved"""
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse('todo_list'))
    
    def test_mark_resolved_url_accessible(self):
        """Test mark resolved URL is accessible"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)  # Redirect
    
    def test_mark_resolved_404_for_nonexistent_todo(self):
        """Test returns 404 for non-existent TODO"""
        url = reverse('todo_resolve', kwargs={'pk': 9999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
    
    def test_mark_resolved_with_already_resolved_todo_is_idempotent(self):
        """Test marking already resolved TODO is idempotent"""
        self.todo.status = 'resolved'
        self.todo.save()
        
        self.client.get(self.url)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.status, 'resolved')


# ============================================================================
# URL TESTS (10 tests)
# ============================================================================

class URLTests(TestCase):
    
    def setUp(self):
        self.todo = Todo.objects.create(title="Test Todo")
    
    def test_todo_list_url_resolves(self):
        """Test todo_list URL resolves to correct view"""
        resolver = resolve('/todos/')
        self.assertEqual(resolver.func.view_class, TodoListView)
    
    def test_todo_create_url_resolves(self):
        """Test todo_create URL resolves to correct view"""
        resolver = resolve('/todos/create/')
        self.assertEqual(resolver.func.view_class, TodoCreateView)
    
    def test_todo_update_url_resolves(self):
        """Test todo_update URL resolves to correct view"""
        resolver = resolve(f'/todos/update/{self.todo.pk}/')
        self.assertEqual(resolver.func.view_class, TodoUpdateView)
    
    def test_todo_delete_url_resolves(self):
        """Test todo_delete URL resolves to correct view"""
        resolver = resolve(f'/todos/delete/{self.todo.pk}/')
        self.assertEqual(resolver.func.view_class, TodoDeleteView)
    
    def test_todo_resolve_url_resolves(self):
        """Test todo_resolve URL resolves to correct view"""
        resolver = resolve(f'/todos/resolve/{self.todo.pk}/')
        self.assertEqual(resolver.func, mark_resolved)
    
    def test_todo_list_reverse_url(self):
        """Test todo_list reverse URL"""
        url = reverse('todo_list')
        self.assertEqual(url, '/todos/')
    
    def test_todo_create_reverse_url(self):
        """Test todo_create reverse URL"""
        url = reverse('todo_create')
        self.assertEqual(url, '/todos/create/')
    
    def test_todo_update_reverse_url_with_pk(self):
        """Test todo_update reverse URL with pk"""
        url = reverse('todo_update', kwargs={'pk': self.todo.pk})
        self.assertEqual(url, f'/todos/update/{self.todo.pk}/')
    
    def test_todo_delete_reverse_url_with_pk(self):
        """Test todo_delete reverse URL with pk"""
        url = reverse('todo_delete', kwargs={'pk': self.todo.pk})
        self.assertEqual(url, f'/todos/delete/{self.todo.pk}/')
    
    def test_todo_resolve_reverse_url_with_pk(self):
        """Test todo_resolve reverse URL with pk"""
        url = reverse('todo_resolve', kwargs={'pk': self.todo.pk})
        self.assertEqual(url, f'/todos/resolve/{self.todo.pk}/')


# ============================================================================
# ADMIN TESTS (5 tests)
# ============================================================================

class TodoAdminTest(TestCase):
    
    def test_todo_registered_in_admin(self):
        """Test TODO model is registered in admin"""
        self.assertIn(Todo, admin.site._registry)
    
    def test_admin_list_display_fields(self):
        """Test admin list_display fields"""
        admin_instance = admin.site._registry[Todo]
        expected_fields = ('title', 'status', 'priority', 'due_date', 'created_at')
        self.assertEqual(admin_instance.list_display, expected_fields)
    
    def test_admin_list_filter_fields(self):
        """Test admin list_filter fields"""
        admin_instance = admin.site._registry[Todo]
        expected_filters = ('status', 'priority', 'created_at')
        self.assertEqual(admin_instance.list_filter, expected_filters)
    
    def test_admin_search_fields(self):
        """Test admin search_fields"""
        admin_instance = admin.site._registry[Todo]
        expected_search = ('title', 'description')
        self.assertEqual(admin_instance.search_fields, expected_search)
    
    def test_admin_list_editable_fields(self):
        """Test admin list_editable fields"""
        admin_instance = admin.site._registry[Todo]
        expected_editable = ('status', 'priority')
        self.assertEqual(admin_instance.list_editable, expected_editable)


# ============================================================================
# INTEGRATION TESTS (7 tests)
# ============================================================================

class IntegrationTests(TestCase):
    
    def setUp(self):
        self.client = Client()
    
    def test_create_and_list_todo_workflow(self):
        """Test complete workflow: create TODO and verify it appears in list"""
        # Create TODO
        create_url = reverse('todo_create')
        data = {'title': 'Integration Test Todo', 'priority': 'high'}
        self.client.post(create_url, data)
        
        # Check it appears in list
        list_url = reverse('todo_list')
        response = self.client.get(list_url)
        self.assertContains(response, 'Integration Test Todo')
    
    def test_create_update_and_delete_todo_workflow(self):
        """Test complete CRUD workflow"""
        # Create
        create_url = reverse('todo_create')
        data = {'title': 'CRUD Test', 'priority': 'medium'}
        self.client.post(create_url, data)
        todo = Todo.objects.get(title='CRUD Test')
        
        # Update
        update_url = reverse('todo_update', kwargs={'pk': todo.pk})
        update_data = {
            'title': 'CRUD Test Updated',
            'priority': 'high',
            'status': 'pending'
        }
        self.client.post(update_url, update_data)
        todo.refresh_from_db()
        self.assertEqual(todo.title, 'CRUD Test Updated')
        
        # Delete
        delete_url = reverse('todo_delete', kwargs={'pk': todo.pk})
        self.client.post(delete_url)
        self.assertEqual(Todo.objects.filter(pk=todo.pk).count(), 0)
    
    def test_create_and_mark_resolved_workflow(self):
        """Test workflow: create TODO and mark as resolved"""
        # Create
        create_url = reverse('todo_create')
        data = {'title': 'To Be Resolved', 'priority': 'low'}
        self.client.post(create_url, data)
        todo = Todo.objects.get(title='To Be Resolved')
        self.assertEqual(todo.status, 'pending')
        
        # Mark resolved
        resolve_url = reverse('todo_resolve', kwargs={'pk': todo.pk})
        self.client.get(resolve_url)
        todo.refresh_from_db()
        self.assertEqual(todo.status, 'resolved')
    
    def test_multiple_todos_creation(self):
        """Test creating multiple TODOs"""
        create_url = reverse('todo_create')
        
        for i in range(5):
            data = {'title': f'Todo {i}', 'priority': 'medium'}
            self.client.post(create_url, data)
        
        self.assertEqual(Todo.objects.count(), 5)
    
    def test_filter_pending_and_resolved_count(self):
        """Test filtering shows correct count of pending and resolved"""
        Todo.objects.create(title='Pending 1', status='pending')
        Todo.objects.create(title='Pending 2', status='pending')
        Todo.objects.create(title='Resolved 1', status='resolved')
        
        list_url = reverse('todo_list')
        
        # Filter pending
        response = self.client.get(list_url + '?status=pending')
        self.assertEqual(len(response.context['todos']), 2)
        
        # Filter resolved
        response = self.client.get(list_url + '?status=resolved')
        self.assertEqual(len(response.context['todos']), 1)
    
    def test_todos_with_same_title_allowed(self):
        """Test TODOs with same title are allowed (no unique constraint)"""
        Todo.objects.create(title='Duplicate')
        Todo.objects.create(title='Duplicate')
        
        self.assertEqual(Todo.objects.filter(title='Duplicate').count(), 2)
    
    def test_complete_crud_cycle(self):
        """Test complete lifecycle of a TODO"""
        # Create
        todo = Todo.objects.create(
            title='Lifecycle Test',
            description='Testing complete lifecycle',
            priority='high',
            due_date=timezone.now() + timedelta(days=3)
        )
        self.assertEqual(todo.status, 'pending')
        
        # Read/Verify
        fetched_todo = Todo.objects.get(pk=todo.pk)
        self.assertEqual(fetched_todo.title, 'Lifecycle Test')
        
        # Update
        fetched_todo.title = 'Lifecycle Test - Updated'
        fetched_todo.status = 'resolved'
        fetched_todo.save()
        
        # Verify update
        updated_todo = Todo.objects.get(pk=todo.pk)
        self.assertEqual(updated_todo.title, 'Lifecycle Test - Updated')
        self.assertEqual(updated_todo.status, 'resolved')
        
        # Delete
        pk = updated_todo.pk
        updated_todo.delete()
        
        # Verify deletion
        self.assertEqual(Todo.objects.filter(pk=pk).count(), 0)