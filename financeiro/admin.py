from django.contrib import admin
from .models import Socio, Banco, Lancamento


@admin.register(Socio)
class SocioAdmin(admin.ModelAdmin):
    list_display = ("nome", "email", "telefone", "total_lancamentos")
    search_fields = ("nome", "email")
    ordering = ("nome",)

    def total_lancamentos(self, obj):
        return obj.lancamentos.count()

    total_lancamentos.short_description = "Total Lançamentos"


@admin.register(Banco)
class BancoAdmin(admin.ModelAdmin):
    list_display = ("nome", "socio_responsavel", "total_entradas", "total_despesas", "resultado_final", "status_info")
    search_fields = ("nome",)
    list_filter = ("socio_responsavel",)
    ordering = ("nome",)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('socio_responsavel')

    def total_entradas(self, obj):
        return f"R$ {obj.total_entradas():.2f}"

    total_entradas.short_description = "Total Entradas"

    def total_despesas(self, obj):
        return f"R$ {obj.total_despesas():.2f}"

    total_despesas.short_description = "Total Despesas"

    def resultado_final(self, obj):
        return f"R$ {obj.resultado_final():.2f}"

    resultado_final.short_description = "Saldo"

    def status_info(self, obj):
        status = obj.status_info
        return f"{status['texto']}"

    status_info.short_description = "Status"


@admin.register(Lancamento)
class LancamentoAdmin(admin.ModelAdmin):
    list_display = ("tipo", "categoria_despesa", "valor_formatado", "cliente", "banco", "socio", "data")
    list_filter = ("tipo", "banco", "categoria_despesa", "data")
    search_fields = (
        "categoria_despesa",
        "descricao",
        "cliente__nome",
        "processo__numero",
        "socio__nome",
    )
    ordering = ("-data",)
    list_per_page = 25
    date_hierarchy = 'data'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'cliente', 'banco', 'socio', 'processo'
        )

    def valor_formatado(self, obj):
        return f"R$ {obj.valor:,.2f}"

    valor_formatado.short_description = "Valor"