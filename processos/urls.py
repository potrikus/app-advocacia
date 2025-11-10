# processos/urls.py
from django.urls import path
from . import views

app_name = 'processos'

urlpatterns = [
    path('', views.lista_processos, name='lista_processos'),
    path('novo/', views.criar_processo, name='criar_processo'),
    path('<int:pk>/', views.detalhe_processo, name='detalhe_processo'),
    path('<int:pk>/editar/', views.editar_processo, name='editar_processo'),
    path('<int:pk>/excluir/', views.excluir_processo, name='excluir_processo'),
]