
from django import forms
from .models import Sale


class SaleForm(forms.ModelForm):

    class Meta:
        model = Sale
        fields = ['product', 'quantity']

        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-control'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'أدخل الكمية المباعة'
            }),
        }

    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']

        if quantity <= 0:
            raise forms.ValidationError(
                'الكمية يجب أن تكون أكبر من صفر.'
            )

        return quantity
