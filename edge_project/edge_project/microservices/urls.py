from django.urls import path
from . import views

app_name = 'microservices'

urlpatterns = [
    path('', views.service_list, name='service_list'),
    path('<int:pk>/', views.service_detail, name='service_detail'),
    path('<int:pk>/toggle/', views.toggle_service, name='toggle'),
]