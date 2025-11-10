from django.urls import path
from . import views

app_name = 'agenda'

urlpatterns = [
    path('', views.CompromissoListView.as_view(), name='lista'),
    path('novo/', views.CompromissoCreateView.as_view(), name='novo'),
    path('editar/<int:pk>/', views.CompromissoUpdateView.as_view(), name='editar'),
    path('excluir/<int:pk>/', views.CompromissoDeleteView.as_view(), name='excluir'),
]