from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q, Count
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Banco, Lancamento, Socio
from .forms import LancamentoForm

@login_required
def dashboard_financeiro(request):
    """Dashboard principal do financeiro"""
    total_receitas = Lancamento.objects.filter(tipo='Receita').aggregate(
        total=Sum('valor')
    )['total'] or 0

    total_despesas = Lancamento.objects.filter(tipo='Despesa').aggregate(
        total=Sum('valor')
    )['total'] or 0

    resultado_geral = total_receitas - total_despesas

    bancos = Banco.objects.all().prefetch_related('lancamentos')

    ultimos_lancamentos = Lancamento.objects.select_related(
        'banco', 'cliente', 'socio', 'processo'
    ).order_by('-data')[:10]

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

    context = {
        'total_receitas': total_receitas,
        'total_despesas': total_despesas,
        'resultado_geral': resultado_geral,
        'bancos': bancos,
        'ultimos_lancamentos': ultimos_lancamentos,
        'receitas_mes': receitas_mes,
        'despesas_mes': despesas_mes,
        'resultado_mes': receitas_mes - despesas_mes,
    }

    return render(request, 'financeiro/dashboard.html', context)

@login_required
def lista_bancos(request):
    """Lista todos os bancos com seus resultados"""
    bancos = Banco.objects.all().prefetch_related('lancamentos')

    total_entradas_geral = sum(banco.total_entradas() for banco in bancos)
    total_despesas_geral = sum(banco.total_despesas() for banco in bancos)
    resultado_geral = total_entradas_geral - total_despesas_geral

    context = {
        'bancos': bancos,
        'total_entradas_geral': total_entradas_geral,
        'total_despesas_geral': total_despesas_geral,
        'resultado_geral': resultado_geral,
    }

    return render(request, 'financeiro/lista_bancos.html', context)

@login_required
def detalhe_banco(request, banco_id):
    """Detalhes de um banco específico com seus lançamentos"""
    banco = get_object_or_404(Banco, id=banco_id)
    lancamentos = banco.lancamentos.select_related('cliente', 'socio', 'processo').order_by('-data')

    periodo = request.GET.get('periodo', 'tudo')
    if periodo == 'mes':
        data_inicio = timezone.now().replace(day=1)
        lancamentos = lancamentos.filter(data__gte=data_inicio)
    elif periodo == '30dias':
        data_inicio = timezone.now() - timedelta(days=30)
        lancamentos = lancamentos.filter(data__gte=data_inicio)

    context = {
        'banco': banco,
        'lancamentos': lancamentos,
        'periodo_selecionado': periodo,
    }

    return render(request, 'financeiro/detalhe_banco.html', context)

@login_required
def lista_lancamentos(request):
    """Lista todos os lançamentos com filtros"""
    lancamentos = Lancamento.objects.select_related(
        'banco', 'cliente', 'socio', 'processo'
    ).order_by('-data')

    tipo_filter = request.GET.get('tipo')
    banco_filter = request.GET.get('banco')
    data_inicio = request.GET.get('data_inicio')
    data_fim = request.GET.get('data_fim')

    if tipo_filter:
        lancamentos = lancamentos.filter(tipo=tipo_filter)

    if banco_filter:
        lancamentos = lancamentos.filter(banco_id=banco_filter)

    if data_inicio:
        lancamentos = lancamentos.filter(data__gte=data_inicio)

    if data_fim:
        lancamentos = lancamentos.filter(data__lte=data_fim)

    bancos = Banco.objects.all()

    context = {
        'lancamentos': lancamentos,
        'bancos': bancos,
        'filtros_aplicados': {
            'tipo': tipo_filter,
            'banco': banco_filter,
            'data_inicio': data_inicio,
            'data_fim': data_fim,
        }
    }

    return render(request, 'financeiro/lista_lancamentos.html', context)

@login_required
def novo_lancamento(request):
    """Cria um novo lançamento financeiro"""
    if request.method == 'POST':
        form = LancamentoForm(request.POST)
        if form.is_valid():
            lancamento = form.save()
            messages.success(request, f'Lançamento de {lancamento.tipo} criado com sucesso!')
            return redirect('financeiro:lista_lancamentos')
    else:
        form = LancamentoForm()

    context = {
        'form': form,
        'titulo': 'Novo Lançamento Financeiro'
    }

    return render(request, 'financeiro/form_lancamento.html', context)

@login_required
def editar_lancamento(request, lancamento_id):
    """Edita um lançamento existente"""
    lancamento = get_object_or_404(Lancamento, id=lancamento_id)

    if request.method == 'POST':
        form = LancamentoForm(request.POST, instance=lancamento)
        if form.is_valid():
            form.save()
            messages.success(request, 'Lançamento atualizado com sucesso!')
            return redirect('financeiro:lista_lancamentos')
    else:
        form = LancamentoForm(instance=lancamento)

    context = {
        'form': form,
        'titulo': f'Editar Lançamento - {lancamento}'
    }

    return render(request, 'financeiro/form_lancamento.html', context)

@login_required
def excluir_lancamento(request, lancamento_id):
    """Exclui um lançamento"""
    lancamento = get_object_or_404(Lancamento, id=lancamento_id)

    if request.method == 'POST':
        lancamento.delete()
        messages.success(request, 'Lançamento excluído com sucesso!')
        return redirect('financeiro:lista_lancamentos')

    context = {
        'lancamento': lancamento
    }

    return render(request, 'financeiro/confirmar_exclusao.html', context)

@login_required
def relatorios(request):
    """Página principal de relatórios"""
    total_receitas = Lancamento.objects.filter(tipo='Receita').aggregate(
        total=Sum('valor')
    )['total'] or 0

    total_despesas = Lancamento.objects.filter(tipo='Despesa').aggregate(
        total=Sum('valor')
    )['total'] or 0

    total_lancamentos = Lancamento.objects.count()
    bancos = Banco.objects.all()

    context = {
        'total_receitas': total_receitas,
        'total_despesas': total_despesas,
        'saldo_geral': total_receitas - total_despesas,
        'total_lancamentos': total_lancamentos,
        'bancos': bancos,
        'current_year': timezone.now().year,
    }

    return render(request, 'financeiro/relatorios.html', context)

@login_required
def relatorio_mensal(request):
    """Relatório mensal detalhado"""
    mes = int(request.GET.get('mes', timezone.now().month))
    ano = int(request.GET.get('ano', timezone.now().year))

    lancamentos_mes = Lancamento.objects.filter(
        data__month=mes,
        data__year=ano
    ).select_related('banco', 'cliente', 'socio')

    receitas = lancamentos_mes.filter(tipo='Receita')
    despesas = lancamentos_mes.filter(tipo='Despesa')

    receitas_mes = receitas.aggregate(total=Sum('valor'))['total'] or 0
    despesas_mes = despesas.aggregate(total=Sum('valor'))['total'] or 0
    saldo_mes = receitas_mes - despesas_mes

    categorias_analise = despesas.values('categoria_despesa').annotate(
        total=Sum('valor'),
        quantidade=Count('id')
    ).order_by('-total')

    for categoria in categorias_analise:
        if despesas_mes > 0:
            categoria['percentual'] = round((categoria['total'] / despesas_mes) * 100, 1)
        else:
            categoria['percentual'] = 0

    context = {
        'mes': mes,
        'ano': ano,
        'receitas_mes': receitas_mes,
        'despesas_mes': despesas_mes,
        'saldo_mes': saldo_mes,
        'receitas': receitas,
        'despesas': despesas,
        'categorias_analise': categorias_analise,
    }

    return render(request, 'financeiro/relatorio_mensal.html', context)