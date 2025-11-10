# processos/admin.py
from django.contrib import admin
from .models import Processo

@admin.register(Processo)
class ProcessoAdmin(admin.ModelAdmin):
    list_display = ['numero_processo', 'cliente', 'tipo_acao', 'status', 'data_abertura']
    list_filter = ['status', 'data_abertura', 'comarca']
    search_fields = ['numero_processo', 'cliente__nome', 'tipo_acao']
    readonly_fields = ['data_abertura']
    list_per_page = 20