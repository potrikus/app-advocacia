# processos/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Processo
from .forms import ProcessoForm


def lista_processos(request):
    """Lista todos os processos"""
    try:
        processos = Processo.objects.all().select_related('cliente')
        return render(request, 'processos/lista_processos.html', {
            'processos': processos
        })
    except Exception as e:
        # View temporária para teste
        return render(request, 'processos/lista_processos.html', {
            'processos': []
        })


def criar_processo(request):
    """Cria um novo processo"""
    if request.method == 'POST':
        form = ProcessoForm(request.POST)
        if form.is_valid():
            processo = form.save()
            messages.success(request, f'Processo {processo.numero_processo} criado com sucesso!')
            return redirect('processos:lista_processos')
    else:
        form = ProcessoForm()

    return render(request, 'processos/form_processo.html', {
        'form': form,
        'titulo': 'Novo Processo'
    })


def detalhe_processo(request, pk):
    """Detalhes de um processo específico"""
    processo = get_object_or_404(Processo.objects.select_related('cliente'), pk=pk)
    return render(request, 'processos/detalhe_processo.html', {
        'processo': processo
    })


def editar_processo(request, pk):
    """Edita um processo existente"""
    processo = get_object_or_404(Processo, pk=pk)

    if request.method == 'POST':
        form = ProcessoForm(request.POST, instance=processo)
        if form.is_valid():
            form.save()
            messages.success(request, f'Processo {processo.numero_processo} atualizado com sucesso!')
            return redirect('processos:lista_processos')
    else:
        form = ProcessoForm(instance=processo)

    return render(request, 'processos/form_processo.html', {
        'form': form,
        'titulo': f'Editar Processo {processo.numero_processo}'
    })


def excluir_processo(request, pk):
    """Exclui um processo"""
    processo = get_object_or_404(Processo, pk=pk)

    if request.method == 'POST':
        numero_processo = processo.numero_processo
        processo.delete()
        messages.success(request, f'Processo {numero_processo} excluído com sucesso!')
        return redirect('processos:lista_processos')

    return render(request, 'processos/confirmar_exclusao.html', {
        'processo': processo
    })