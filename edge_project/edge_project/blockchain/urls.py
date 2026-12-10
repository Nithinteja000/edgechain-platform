from django.urls import path
from . import views

app_name = 'blockchain'

urlpatterns = [
    path('ledger/', views.blockchain_ledger, name='ledger'),
    path('block/<int:pk>/', views.block_detail, name='block_detail'),
    path('pbft/', views.pbft_dashboard, name='pbft'),
]