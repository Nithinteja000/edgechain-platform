from django.contrib import admin
from .models import MicroService, DeploymentLog

admin.site.register(MicroService)
admin.site.register(DeploymentLog)