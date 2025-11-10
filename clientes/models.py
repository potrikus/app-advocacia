from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator


class Cliente(models.Model):
    FORMA_PAGAMENTO_CHOICES = [
        ('avista', 'À Vista'),
        ('parcelado', 'Parcelado'),
    ]

    # Campos existentes
    nome = models.CharField(max_length=150)
    cpf_cnpj = models.CharField(max_length=20, unique=True, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    endereco = models.CharField(max_length=200, blank=True, null=True)
    cidade = models.CharField(max_length=100, blank=True, null=True)
    estado = models.CharField(max_length=2, blank=True, null=True)
    cep = models.CharField(max_length=10, blank=True, null=True)
    data_cadastro = models.DateTimeField(auto_now_add=True)
    observacoes = models.TextField(blank=True, null=True)

    # Novos campos solicitados
    valor_devendo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Valor Devendo"
    )
    forma_pagamento = models.CharField(
        max_length=20,
        choices=FORMA_PAGAMENTO_CHOICES,
        default='avista',
        verbose_name="Forma de Pagamento"
    )
    numero_parcelas = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name="Número de Parcelas"
    )

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['nome']

    def __str__(self):
        return self.nome

    def parcelas_atrasadas(self):
        """Retorna as parcelas atrasadas do cliente"""
        return self.parcelas.filter(status='atrasada')

    def total_parcelas_pendentes(self):
        """Retorna o total de parcelas pendentes"""
        return self.parcelas.filter(status__in=['pendente', 'atrasada']).count()

    def atualizar_valor_devendo(self):
        """Atualiza o valor total que o cliente está devendo"""
        total_pendente = self.parcelas.filter(
            status__in=['pendente', 'atrasada']
        ).aggregate(total=models.Sum('valor'))['total'] or 0
        self.valor_devendo = total_pendente
        self.save()


class Parcela(models.Model):
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('paga', 'Paga'),
        ('atrasada', 'Atrasada'),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name='parcelas'
    )
    numero_parcela = models.IntegerField(verbose_name="Nº da Parcela")
    valor = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    data_vencimento = models.DateField(verbose_name="Data de Vencimento")
    data_pagamento = models.DateField(
        null=True,
        blank=True,
        verbose_name="Data de Pagamento"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pendente'
    )
    data_criacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Parcela"
        verbose_name_plural = "Parcelas"
        ordering = ['cliente', 'numero_parcela']
        unique_together = ['cliente', 'numero_parcela']

    def __str__(self):
        return f"Parcela {self.numero_parcela} - {self.cliente.nome}"

    def save(self, *args, **kwargs):
        # Atualiza status baseado na data de vencimento
        if self.data_vencimento < timezone.now().date() and self.status == 'pendente':
            self.status = 'atrasada'
        super().save(*args, **kwargs)

        # Atualiza o valor devendo do cliente
        self.cliente.atualizar_valor_devendo()

    def marcar_como_paga(self):
        """Marca a parcela como paga"""
        self.status = 'paga'
        self.data_pagamento = timezone.now().date()
        self.save()


class Notificacao(models.Model):
    TIPO_CHOICES = [
        ('atraso', 'Parcela Atrasada'),
        ('vencimento_proximo', 'Vencimento Próximo'),
        ('geral', 'Geral'),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name='notificacoes'
    )
    parcela = models.ForeignKey(
        Parcela,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notificacoes'
    )
    titulo = models.CharField(max_length=200)
    mensagem = models.TextField()
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='geral')
    data_notificacao = models.DateTimeField(auto_now_add=True)
    data_leitura = models.DateTimeField(null=True, blank=True)
    lida = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Notificação"
        verbose_name_plural = "Notificações"
        ordering = ['-data_notificacao']

    def __str__(self):
        return f"Notificação - {self.cliente.nome}"

    def marcar_como_lida(self):
        """Marca a notificação como lida"""
        self.lida = True
        self.data_leitura = timezone.now()
        self.save()