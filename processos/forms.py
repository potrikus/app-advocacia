# processos/forms.py
from django import forms
from .models import Processo

class ProcessoForm(forms.ModelForm):
    class Meta:
        model = Processo
        fields = [
            'cliente', 'numero_processo', 'tipo_acao', 'descricao',
            'vara', 'comarca', 'status', 'data_abertura',
            'data_encerramento', 'observacoes'
        ]
        widgets = {
            'data_abertura': forms.DateInput(attrs={'type': 'date'}),
            'data_encerramento': forms.DateInput(attrs={'type': 'date'}),
            'descricao': forms.Textarea(attrs={'rows': 4}),
            'observacoes': forms.Textarea(attrs={'rows': 3}),
        }