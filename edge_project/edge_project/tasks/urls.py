from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('submit/', views.task_submit, name='task_submit'),
    path('<int:pk>/', views.task_detail, name='task_detail'),
    path('<int:pk>/status/', views.task_status, name='task_status'),
]