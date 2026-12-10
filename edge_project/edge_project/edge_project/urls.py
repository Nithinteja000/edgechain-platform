from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

def home_redirect(request):
    if request.user.is_authenticated:
        return redirect('monitoring:dashboard')
    return redirect('accounts:login')

urlpatterns = [
    path('', home_redirect),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('tasks/', include('tasks.urls')),
    path('blockchain/', include('blockchain.urls')),
    path('edge-nodes/', include('edge_nodes.urls')),
    path('monitoring/', include('monitoring.urls')),
    path('microservices/', include('microservices.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)