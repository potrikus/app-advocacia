from django.contrib import admin
from .models import Cliente

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nome', 'email', 'telefone', 'cidade', 'data_cadastro']
    list_filter = ['cidade', 'estado', 'data_cadastro']
    search_fields = ['nome', 'email', 'cpf_cnpj']
    ordering = ['nome']