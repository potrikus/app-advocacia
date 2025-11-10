from django import forms
from .models import Lancamento


class LancamentoForm(forms.ModelForm):
    class Meta:
        model = Lancamento
        fields = [
            'banco', 'socio', 'cliente', 'processo', 'tipo',
            'categoria_despesa', 'descricao', 'valor', 'data', 'observacoes'
        ]
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'descricao': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'observacoes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'valor': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01', 'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-control'}),
            'banco': forms.Select(attrs={'class': 'form-control'}),
            'socio': forms.Select(attrs={'class': 'form-control'}),
            'cliente': forms.Select(attrs={'class': 'form-control'}),
            'processo': forms.Select(attrs={'class': 'form-control'}),
            'categoria_despesa': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cliente'].required = False
        self.fields['processo'].required = False
        self.fields['observacoes'].required = False
        self.fields['categoria_despesa'].required = False