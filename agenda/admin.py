from django.contrib import admin
from .models import Compromisso

@admin.register(Compromisso)
class CompromissoAdmin(admin.ModelAdmin):
    list_display = ['descricao', 'cliente', 'processo', 'data_hora', 'local', 'concluido']
    list_filter = ['concluido', 'data_hora', 'cliente']
    search_fields = ['descricao', 'local', 'cliente__nome']
    list_editable = ['concluido']
    date_hierarchy = 'data_hora'
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('descricao', 'data_hora', 'local')
        }),
        ('Relacionamentos', {
            'fields': ('cliente', 'processo'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('concluido',)
        }),
    )