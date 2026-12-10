from django.contrib import admin
from .models import Block, PBFTConsensus

admin.site.register(Block)
admin.site.register(PBFTConsensus)