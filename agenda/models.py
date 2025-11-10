from django.db import models
from django.utils import timezone
from clientes.models import Cliente
from processos.models import Processo

class Compromisso(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='compromissos', blank=True, null=True)
    processo = models.ForeignKey(Processo, on_delete=models.CASCADE, related_name='compromissos', blank=True, null=True)
    descricao = models.TextField()
    data_hora = models.DateTimeField(default=timezone.now)
    local = models.CharField(max_length=200, blank=True, null=True)
    concluido = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Compromisso"
        verbose_name_plural = "Compromissos"
        ordering = ['-data_hora']

    def __str__(self):
        return f"{self.descricao} - {self.data_hora}"
