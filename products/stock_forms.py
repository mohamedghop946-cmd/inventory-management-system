
from django import forms
from .models import StockMovement


class StockMovementForm(forms.ModelForm):

    class Meta:
        model = StockMovement
        fields = ['product', 'movement_type', 'quantity', 'reason']

        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-control'
            }),
            'movement_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1'
            }),
            'reason': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'سبب حركة المخزون'
            }),
        }

    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']

        if quantity <= 0:
            raise forms.ValidationError('الكمية يجب أن تكون أكبر من صفر.')

        return quantity
