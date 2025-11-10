# management/commands/verificar_parcelas_atrasadas.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from seu_app.models import Parcela, Notificacao


class Command(BaseCommand):
    help = 'Verifica e atualiza parcelas atrasadas'

    def handle(self, *args, **options):
        hoje = timezone.now().date()
        parcelas_atrasadas = Parcela.objects.filter(
            data_vencimento__lt=hoje,
            status='pendente'
        )

        for parcela in parcelas_atrasadas:
            parcela.status = 'atrasada'
            parcela.save()

            # Cria notificação de atraso
            Notificacao.objects.create(
                cliente=parcela.cliente,
                parcela=parcela,
                titulo=f"Parcela Atrasada - {parcela.numero_parcela}",
                mensagem=f"A parcela {parcela.numero_parcela} venceu em {parcela.data_vencimento}",
                tipo='atraso'
            )

        self.stdout.write(
            self.style.SUCCESS(f'{parcelas_atrasadas.count()} parcelas atualizadas como atrasadas')
        )