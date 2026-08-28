from django import forms
from .models import Product, Customer, Sale


# ===============================
# PRODUCT FORM
# ===============================

class ProductForm(forms.ModelForm):

    class Meta:
        model = Product

        fields = [
            'name',
            'category',
            'cost_price',
            'price',
            'stock'
        ]


# ===============================
# CUSTOMER FORM
# ===============================

class CustomerForm(forms.ModelForm):

    class Meta:
        model = Customer

        fields = [
            'name',
            'phone',
            'email',
            'address'
        ]


# ===============================
# SALE FORM
# ===============================

class SaleCreateForm(forms.Form):

    customer = forms.ModelChoiceField(
        queryset=Customer.objects.all(),
        required=False
    )

    product = forms.ModelChoiceField(
        queryset=Product.objects.all()
    )

    quantity = forms.IntegerField(
        min_value=1
    )

    payment_method = forms.ChoiceField(
        choices=Sale.PAYMENT_CHOICES
    )