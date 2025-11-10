from django.urls import path
from . import views

app_name = 'financeiro'

urlpatterns = [
    # Dashboard
    path('', views.dashboard_financeiro, name='dashboard'),

    # Bancos
    path('bancos/', views.lista_bancos, name='lista_bancos'),
    path('banco/<int:banco_id>/', views.detalhe_banco, name='detalhe_banco'),

    # Lançamentos
    path('lancamentos/', views.lista_lancamentos, name='lista_lancamentos'),
    path('lancamento/novo/', views.novo_lancamento, name='novo_lancamento'),
    path('lancamento/editar/<int:lancamento_id>/', views.editar_lancamento, name='editar_lancamento'),
    path('lancamento/excluir/<int:lancamento_id>/', views.excluir_lancamento, name='excluir_lancamento'),

    # Relatórios
    path('relatorios/', views.relatorios, name='relatorios'),
    path('relatorio/mensal/', views.relatorio_mensal, name='relatorio_mensal'),
]