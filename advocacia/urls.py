# advocacia/urls.py (ATUALIZAR)
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from clientes.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('clientes/', include(('clientes.urls', 'clientes'), namespace='clientes')),
    path('agenda/', include(('agenda.urls', 'agenda'), namespace='agenda')),
    path('processos/', include(('processos.urls', 'processos'), namespace='processos')),  # NOVO
    path('financeiro/', include(('financeiro.urls', 'financeiro'), namespace='financeiro')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)