from django.urls import path
from . import views

app_name = 'edge_nodes'

urlpatterns = [
    path('', views.node_list, name='node_list'),
    path('<int:pk>/', views.node_detail, name='node_detail'),
    path('<int:pk>/update-load/', views.node_update_load, name='update_load'),
]