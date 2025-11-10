from django.db import models
from django.utils import timezone
from clientes.models import Cliente

class Processo(models.Model):
    STATUS_CHOICES = [
        ('Em andamento', 'Em andamento'),
        ('Concluído', 'Concluído'),
        ('Arquivado', 'Arquivado'),
        ('Suspenso', 'Suspenso'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='processos')
    numero_processo = models.CharField(max_length=50, unique=True, blank=True, default="Indefinido")
    tipo_acao = models.CharField(max_length=100, blank=True, default="Indeterminado")
    descricao = models.TextField(blank=True, null=True)
    vara = models.CharField(max_length=100, blank=True, null=True)
    comarca = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Em andamento')
    data_abertura = models.DateField(default=timezone.now)
    data_encerramento = models.DateField(blank=True, null=True)
    observacoes = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Processo"
        verbose_name_plural = "Processos"
        ordering = ['-data_abertura']

    def __str__(self):
        return f"{self.numero_processo} - {self.cliente.nome}"
