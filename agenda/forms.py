from django import forms
from .models import Compromisso

class CompromissoForm(forms.ModelForm):
    class Meta:
        model = Compromisso
        fields = ['cliente', 'processo', 'descricao', 'data_hora', 'local', 'concluido']
        widgets = {
            'data_hora': forms.DateTimeInput(
                attrs={
                    'type': 'datetime-local',
                    'class': 'form-control'
                },
                format='%Y-%m-%dT%H:%M'
            ),
            'descricao': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Descreva o compromisso...'
            }),
            'local': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Local do compromisso...'
            }),
            'cliente': forms.Select(attrs={'class': 'form-control'}),
            'processo': forms.Select(attrs={'class': 'form-control'}),
            'concluido': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }