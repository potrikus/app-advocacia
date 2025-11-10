from django.urls import path
from . import views

app_name = 'clientes'

urlpatterns = [
    path('', views.lista_clientes, name='lista_clientes'),
    path('novo/', views.criar_cliente, name='criar_cliente'),
    path('<int:pk>/', views.detalhes_cliente, name='detalhes_cliente'),
    path('<int:pk>/editar/', views.editar_cliente, name='editar_cliente'),
    path('<int:pk>/excluir/', views.excluir_cliente, name='excluir_cliente'),

    # Novas URLs para funcionalidades financeiras
    path('<int:pk>/parcelas/', views.lista_parcelas, name='lista_parcelas'),
    path('<int:pk>/parcelas/nova/', views.criar_parcela, name='criar_parcela'),
    path('parcelas/<int:parcela_pk>/pagar/', views.pagar_parcela, name='pagar_parcela'),
    path('<int:pk>/notificacoes/', views.lista_notificacoes, name='lista_notificacoes'),
    path('notificacoes/<int:notificacao_pk>/ler/', views.marcar_notificacao_lida, name='marcar_notificacao_lida'),
    path('dashboard/', views.dashboard_financeiro, name='dashboard_financeiro'),
]