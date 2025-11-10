from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db.models import Sum
from clientes.models import Cliente
from processos.models import Processo

class Socio(models.Model):
    nome = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    # REMOVA esta linha: ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Sócio"
        verbose_name_plural = "Sócios"

    def __str__(self):
        return self.nome

class Banco(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    socio_responsavel = models.ForeignKey(
        Socio, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='bancos_responsaveis'
    )
    socios = models.ManyToManyField(Socio, related_name='bancos', blank=True)
    # REMOVA esta linha: ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(default=timezone.now)

    def total_entradas(self):
        result = self.lancamentos.filter(tipo='Receita').aggregate(
            total=Sum('valor')
        )['total'] or 0
        return result

    def total_despesas(self):
        result = self.lancamentos.filter(tipo='Despesa').aggregate(
            total=Sum('valor')
        )['total'] or 0
        return result

    def resultado_final(self):
        return self.total_entradas() - self.total_despesas()

    @property
    def status_info(self):
        resultado = self.resultado_final()
        if resultado > 0:
            return {"classe": "success", "texto": "Lucro"}
        elif resultado < 0:
            return {"classe": "danger", "texto": "Prejuízo"}
        return {"classe": "secondary", "texto": "Neutro"}

    class Meta:
        verbose_name = "Banco"
        verbose_name_plural = "Bancos"

    def __str__(self):
        return self.nome

class Lancamento(models.Model):
    TIPO_CHOICES = [
        ('Receita', 'Receita'),
        ('Despesa', 'Despesa'),
    ]

    banco = models.ForeignKey(
        Banco, on_delete=models.CASCADE, related_name='lancamentos', null=True, blank=True,
        help_text="Selecione o banco que receberá ou de onde sairá o valor"
    )
    socio = models.ForeignKey(
        Socio, on_delete=models.SET_NULL, null=True, blank=True, related_name='lancamentos',
        help_text="Selecione o sócio responsável por este lançamento"
    )
    cliente = models.ForeignKey(
        Cliente, on_delete=models.CASCADE, related_name='lancamentos', blank=True, null=True
    )
    processo = models.ForeignKey(
        Processo, on_delete=models.CASCADE, related_name='lancamentos', blank=True, null=True
    )
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    categoria_despesa = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Digite o tipo de despesa (ex: Água, Luz, Internet...)"
    )
    descricao = models.TextField(blank=True, null=True)
    valor = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    data = models.DateField(default=timezone.now)
    observacoes = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Lançamento Financeiro"
        verbose_name_plural = "Lançamentos Financeiros"
        ordering = ['-data']

    def clean(self):
        if self.tipo == 'Despesa' and not self.categoria_despesa:
            raise ValidationError("Para lançamentos do tipo 'Despesa', informe a categoria.")

    def __str__(self):
        socio_nome = self.socio.nome if self.socio else "Sem sócio"
        cliente_nome = self.cliente.nome if self.cliente else "Sem cliente"
        banco_nome = self.banco.nome if self.banco else "Sem banco"
        if self.tipo == 'Despesa' and self.categoria_despesa:
            return f"Despesa ({self.categoria_despesa}) - R${self.valor:.2f} | Sócio: {socio_nome} | Banco: {banco_nome} | Cliente: {cliente_nome}"
        return f"{self.tipo} - R${self.valor:.2f} | Sócio: {socio_nome} | Banco: {banco_nome} | Cliente: {cliente_nome}"