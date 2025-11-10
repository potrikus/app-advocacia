from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from .models import Cliente, Parcela, Notificacao
from .forms import ClienteForm, ParcelaForm


def home(request):
    """Página inicial do sistema"""
    try:
        # Estatísticas básicas
        total_clientes = Cliente.objects.count()

        # Clientes com parcelas atrasadas
        clientes_com_atraso = Cliente.objects.filter(
            parcelas__status='atrasada'
        ).distinct().count()

        # Total devido
        total_devendo = Cliente.objects.aggregate(
            total=Sum('valor_devendo')
        )['total'] or 0

        # Próximos vencimentos (7 dias)
        data_limite = timezone.now().date() + timedelta(days=7)
        proximos_vencimentos = Parcela.objects.filter(
            data_vencimento__lte=data_limite,
            status='pendente'
        ).count()

        context = {
            'total_clientes': total_clientes,
            'clientes_com_atraso': clientes_com_atraso,
            'total_devendo': total_devendo,
            'proximos_vencimentos': proximos_vencimentos,
        }
        return render(request, 'home.html', context)

    except Exception as e:
        # Se houver erro (tabelas não criadas ainda), mostra página básica
        context = {
            'total_clientes': 0,
            'clientes_com_atraso': 0,
            'total_devendo': 0,
            'proximos_vencimentos': 0,
        }
        return render(request, 'home.html', context)


# VIEWS PRINCIPAIS DOS CLIENTES
def lista_clientes(request):
    """Lista todos os clientes"""
    clientes = Cliente.objects.all()

    # Calcular estatísticas para o template
    total_devendo = sum(cliente.valor_devendo for cliente in clientes)
    clientes_com_atraso = [cliente for cliente in clientes if cliente.parcelas_atrasadas().exists()]
    clientes_em_dia = [cliente for cliente in clientes if not cliente.parcelas_atrasadas().exists()]

    context = {
        'clientes': clientes,
        'total_devendo': total_devendo,
        'clientes_com_atraso': clientes_com_atraso,
        'clientes_em_dia': clientes_em_dia,
    }
    return render(request, 'clientes/lista_clientes.html', context)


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


# VIEWS DAS PARCELAS
def lista_parcelas(request, pk):
    """Lista todas as parcelas de um cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    parcelas = cliente.parcelas.all().order_by('data_vencimento')

    total_pendente = parcelas.filter(status__in=['pendente', 'atrasada']).aggregate(
        total=Sum('valor')
    )['total'] or 0

    parcelas_atrasadas = parcelas.filter(status='atrasada').count()

    context = {
        'cliente': cliente,
        'parcelas': parcelas,
        'total_pendente': total_pendente,
        'parcelas_atrasadas': parcelas_atrasadas,
        'today': timezone.now().date()
    }
    return render(request, 'clientes/lista_parcelas.html', context)


def criar_parcela(request, pk):
    """Cria uma nova parcela para o cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)

    if request.method == 'POST':
        form = ParcelaForm(request.POST)
        if form.is_valid():
            parcela = form.save(commit=False)
            parcela.cliente = cliente
            parcela.save()

            messages.success(request, f'Parcela {parcela.numero_parcela} criada com sucesso!')
            return redirect('clientes:lista_parcelas', pk=cliente.pk)
    else:
        form = ParcelaForm(initial={'cliente': cliente})

    context = {
        'form': form,
        'cliente': cliente,
        'titulo': f'Nova Parcela - {cliente.nome}'
    }
    return render(request, 'clientes/form_parcela.html', context)


def pagar_parcela(request, parcela_pk):
    """Marca uma parcela como paga"""
    parcela = get_object_or_404(Parcela, pk=parcela_pk)

    if request.method == 'POST':
        parcela.marcar_como_paga()
        messages.success(request, f'Parcela {parcela.numero_parcela} marcada como paga!')
        return redirect('clientes:lista_parcelas', pk=parcela.cliente.pk)

    return render(request, 'clientes/confirmar_pagamento.html', {'parcela': parcela})


# VIEWS DAS NOTIFICAÇÕES
def lista_notificacoes(request, pk):
    """Lista notificações do cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    notificacoes = cliente.notificacoes.all().order_by('-data_notificacao')

    # Marcar notificações não lidas como lidas ao visualizar
    notificacoes_nao_lidas = notificacoes.filter(lida=False)
    for notificacao in notificacoes_nao_lidas:
        notificacao.marcar_como_lida()

    context = {
        'cliente': cliente,
        'notificacoes': notificacoes,
    }
    return render(request, 'clientes/lista_notificacoes.html', context)


def marcar_notificacao_lida(request, notificacao_pk):
    """Marca uma notificação específica como lida"""
    notificacao = get_object_or_404(Notificacao, pk=notificacao_pk)
    notificacao.marcar_como_lida()
    messages.success(request, 'Notificação marcada como lida!')
    return redirect('clientes:lista_notificacoes', pk=notificacao.cliente.pk)


# DASHBOARD FINANCEIRO
def dashboard_financeiro(request):
    """Dashboard com resumo financeiro dos clientes"""
    # Clientes com parcelas atrasadas
    clientes_com_atraso = Cliente.objects.filter(
        parcelas__status='atrasada'
    ).distinct()

    # Totais gerais
    total_devendo = Cliente.objects.aggregate(
        total=Sum('valor_devendo')
    )['total'] or 0

    # Estatísticas de parcelas
    total_parcelas_pendentes = Parcela.objects.filter(
        status__in=['pendente', 'atrasada']
    ).count()

    total_parcelas_pagas = Parcela.objects.filter(status='paga').count()

    # Próximos vencimentos (7 dias)
    data_limite = timezone.now().date() + timedelta(days=7)
    proximas_parcelas = Parcela.objects.filter(
        data_vencimento__lte=data_limite,
        status='pendente'
    ).order_by('data_vencimento')[:10]

    # Notificações recentes
    notificacoes_recentes = Notificacao.objects.filter(
        lida=False
    ).order_by('-data_notificacao')[:5]

    context = {
        'clientes_com_atraso': clientes_com_atraso,
        'total_devendo': total_devendo,
        'total_parcelas_pendentes': total_parcelas_pendentes,
        'total_parcelas_pagas': total_parcelas_pagas,
        'proximas_parcelas': proximas_parcelas,
        'notificacoes_recentes': notificacoes_recentes,
    }
    return render(request, 'clientes/dashboard_financeiro.html', context)