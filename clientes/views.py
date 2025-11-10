from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from datetime import datetime
from .models import Cliente
from .forms import ClienteForm
# Importações do financeiro
from financeiro.models import Lancamento, Banco


def home(request):
    """Página inicial com dashboard financeiro"""
    # Cálculos financeiros para o dashboard
    try:
        # Totais gerais
        total_receitas = Lancamento.objects.filter(tipo='Receita').aggregate(
            total=Sum('valor')
        )['total'] or 0

        total_despesas = Lancamento.objects.filter(tipo='Despesa').aggregate(
            total=Sum('valor')
        )['total'] or 0

        saldo_geral = total_receitas - total_despesas

        # Métricas do mês atual
        mes_atual = timezone.now().month
        ano_atual = timezone.now().year

        receitas_mes = Lancamento.objects.filter(
            tipo='Receita',
            data__month=mes_atual,
            data__year=ano_atual
        ).aggregate(total=Sum('valor'))['total'] or 0

        despesas_mes = Lancamento.objects.filter(
            tipo='Despesa',
            data__month=mes_atual,
            data__year=ano_atual
        ).aggregate(total=Sum('valor'))['total'] or 0

        saldo_mes = receitas_mes - despesas_mes

        # Últimos lançamentos (5 mais recentes)
        ultimos_lancamentos = Lancamento.objects.select_related(
            'banco', 'cliente', 'socio'
        ).order_by('-data')[:5]

        # Status dos bancos
        bancos = Banco.objects.all()[:4]  # Limitar a 4 bancos para não poluir

        context = {
            # Métricas gerais
            'total_receitas': total_receitas,
            'total_despesas': total_despesas,
            'saldo_geral': saldo_geral,

            # Métricas do mês
            'receitas_mes': receitas_mes,
            'despesas_mes': despesas_mes,
            'saldo_mes': saldo_mes,

            # Dados detalhados
            'ultimos_lancamentos': ultimos_lancamentos,
            'bancos': bancos,

            # Flags para template
            'tem_dados_financeiros': Lancamento.objects.exists(),
        }

    except Exception as e:
        # Caso haja erro (tabelas não criadas, etc.)
        context = {
            'tem_dados_financeiros': False,
            'erro_financeiro': str(e)
        }

    return render(request, 'home.html', context)


# ... (mantenha as outras views como estão) ...
def lista_clientes(request):
    """Lista todos os clientes"""
    clientes = Cliente.objects.all()
    return render(request, 'clientes/lista_clientes.html', {'clientes': clientes})


def detalhes_cliente(request, pk):
    """Detalhes de um cliente específico"""
    cliente = get_object_or_404(Cliente, pk=pk)
    return render(request, 'clientes/detalhes_cliente.html', {'cliente': cliente})


def criar_cliente(request):
    """Cria um novo cliente"""
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente criado com sucesso!')
            return redirect('clientes:lista_clientes')
    else:
        form = ClienteForm()

    return render(request, 'clientes/form_cliente.html', {'form': form, 'titulo': 'Criar Cliente'})


def editar_cliente(request, pk):
    """Edita um cliente existente"""
    cliente = get_object_or_404(Cliente, pk=pk)

    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente atualizado com sucesso!')
            return redirect('clientes:lista_clientes')
    else:
        form = ClienteForm(instance=cliente)

    return render(request, 'clientes/form_cliente.html', {'form': form, 'titulo': 'Editar Cliente'})


def excluir_cliente(request, pk):
    """Exclui um cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente excluído com sucesso!')
        return redirect('clientes:lista_clientes')

    return render(request, 'clientes/confirmar_exclusao.html', {'cliente': cliente})