from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.utils import timezone
from django.db.models import Q
from django.contrib import messages
from .models import Compromisso
from .forms import CompromissoForm


class CompromissoListView(ListView):
    model = Compromisso
    template_name = 'agenda/lista.html'
    context_object_name = 'compromissos'
    paginate_by = 10

    def get_queryset(self):
        queryset = Compromisso.objects.all().select_related('cliente', 'processo')

        # Filtros
        filtro = self.request.GET.get('filtro', 'todos')
        busca = self.request.GET.get('busca', '')

        if filtro == 'hoje':
            queryset = queryset.filter(data_hora__date=timezone.now().date())
        elif filtro == 'futuros':
            queryset = queryset.filter(data_hora__gte=timezone.now())
        elif filtro == 'passados':
            queryset = queryset.filter(data_hora__lt=timezone.now())
        elif filtro == 'pendentes':
            queryset = queryset.filter(concluido=False)
        elif filtro == 'concluidos':
            queryset = queryset.filter(concluido=True)

        if busca:
            queryset = queryset.filter(
                Q(descricao__icontains=busca) |
                Q(local__icontains=busca) |
                Q(cliente__nome__icontains=busca)
            )

        return queryset.order_by('data_hora')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filtro_atual'] = self.request.GET.get('filtro', 'todos')
        context['busca_atual'] = self.request.GET.get('busca', '')
        context['total_compromissos'] = self.get_queryset().count()
        return context


class CompromissoCreateView(CreateView):
    model = Compromisso
    form_class = CompromissoForm
    template_name = 'agenda/form.html'
    success_url = reverse_lazy('agenda:lista')

    def form_valid(self, form):
        messages.success(self.request, 'Compromisso criado com sucesso!')
        return super().form_valid(form)


class CompromissoUpdateView(UpdateView):
    model = Compromisso
    form_class = CompromissoForm
    template_name = 'agenda/form.html'
    success_url = reverse_lazy('agenda:lista')

    def form_valid(self, form):
        messages.success(self.request, 'Compromisso atualizado com sucesso!')
        return super().form_valid(form)


class CompromissoDeleteView(DeleteView):
    model = Compromisso
    template_name = 'agenda/confirmar_exclusao.html'
    success_url = reverse_lazy('agenda:lista')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Compromisso excluído com sucesso!')
        return super().delete(request, *args, **kwargs)