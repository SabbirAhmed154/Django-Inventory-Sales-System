from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

from django.db import transaction
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncDate, TruncMonth

from .models import Product, Customer, Sale, SaleItem
from .forms import ProductForm, CustomerForm, SaleCreateForm


# ===============================
# REGISTER
# ===============================

def register(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect('dashboard')

    else:

        form = UserCreationForm()

    return render(
        request,
        'registration/register.html',
        {
            'form': form
        }
    )


# ===============================
# DASHBOARD
# ===============================

@login_required
def dashboard(request):

    total_products = Product.objects.count()
    total_customers = Customer.objects.count()
    total_sales = Sale.objects.count()

    # Total Revenue
    total_revenue = (
        Sale.objects.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
    )

    # Total Profit
    total_profit = (
        Sale.objects.aggregate(
            total=Sum('total_profit')
        )['total'] or 0
    )

    # Latest 5 Sales
    recent_sales = Sale.objects.order_by(
        '-sale_date'
    )[:5]

    # Low Stock Products
    low_stock_products = Product.objects.filter(
        stock__lte=5
    ).order_by('stock')

    context = {
        'total_products': total_products,
        'total_customers': total_customers,
        'total_sales': total_sales,
        'total_revenue': total_revenue,
        'total_profit': total_profit,
        'recent_sales': recent_sales,
        'low_stock_products': low_stock_products,
    }

    return render(
        request,
        'inventory/dashboard.html',
        context
    )


# ===============================
# PRODUCTS
# ===============================

@login_required
def product_list(request):

    query = request.GET.get('q', '')

    products = Product.objects.all()

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(category__icontains=query)
        )

    return render(
        request,
        'inventory/product_list.html',
        {
            'products': products
        }
    )


@login_required
def product_add(request):

    form = ProductForm(
        request.POST or None
    )

    if form.is_valid():
        form.save()
        return redirect('product_list')

    return render(
        request,
        'inventory/form.html',
        {
            'form': form,
            'title': 'Add Product'
        }
    )


@login_required
def product_edit(request, pk):

    product = get_object_or_404(
        Product,
        pk=pk
    )

    form = ProductForm(
        request.POST or None,
        instance=product
    )

    if form.is_valid():
        form.save()
        return redirect('product_list')

    return render(
        request,
        'inventory/form.html',
        {
            'form': form,
            'title': 'Edit Product'
        }
    )


@login_required
def product_delete(request, pk):

    product = get_object_or_404(
        Product,
        pk=pk
    )

    if request.method == 'POST':
        product.delete()
        return redirect('product_list')

    return render(
        request,
        'inventory/confirm_delete.html',
        {
            'object': product,
            'title': 'Delete Product'
        }
    )


# ===============================
# CUSTOMERS
# ===============================

@login_required
def customer_list(request):

    query = request.GET.get('q', '')

    customers = Customer.objects.all()

    if query:
        customers = customers.filter(
            Q(name__icontains=query) |
            Q(phone__icontains=query)
        )

    return render(
        request,
        'inventory/customer_list.html',
        {
            'customers': customers
        }
    )


@login_required
def customer_add(request):

    form = CustomerForm(
        request.POST or None
    )

    if form.is_valid():
        form.save()
        return redirect('customer_list')

    return render(
        request,
        'inventory/form.html',
        {
            'form': form,
            'title': 'Add Customer'
        }
    )


@login_required
def customer_edit(request, pk):

    customer = get_object_or_404(
        Customer,
        pk=pk
    )

    form = CustomerForm(
        request.POST or None,
        instance=customer
    )

    if form.is_valid():
        form.save()
        return redirect('customer_list')

    return render(
        request,
        'inventory/form.html',
        {
            'form': form,
            'title': 'Edit Customer'
        }
    )


@login_required
def customer_delete(request, pk):

    customer = get_object_or_404(
        Customer,
        pk=pk
    )

    if request.method == 'POST':
        customer.delete()
        return redirect('customer_list')

    return render(
        request,
        'inventory/confirm_delete.html',
        {
            'object': customer,
            'title': 'Delete Customer'
        }
    )


# ===============================
# SALES
# ===============================

@login_required
def sale_list(request):

    sales = Sale.objects.order_by(
        '-sale_date'
    )

    return render(
        request,
        'inventory/sale_list.html',
        {
            'sales': sales
        }
    )


@login_required
def sale_create(request):

    form = SaleCreateForm(
        request.POST or None
    )

    if form.is_valid():

        customer = form.cleaned_data[
            'customer'
        ]

        product = form.cleaned_data[
            'product'
        ]

        quantity = form.cleaned_data[
            'quantity'
        ]

        payment_method = form.cleaned_data[
            'payment_method'
        ]

        # =========================
        # STOCK CHECK
        # =========================

        if quantity > product.stock:

            form.add_error(
                'quantity',
                'Not enough stock available.'
            )

        else:

            with transaction.atomic():

                # =========================
                # TOTAL SALES AMOUNT
                # =========================

                total = (
                    product.price *
                    quantity
                )

                # =========================
                # PROFIT CALCULATION
                # =========================

                total_profit = (
                    (
                        product.price -
                        product.cost_price
                    )
                    * quantity
                )

                # =========================
                # CREATE SALE
                # =========================

                sale = Sale.objects.create(
                    customer=customer,
                    payment_method=payment_method,
                    total_amount=total,
                    total_profit=total_profit
                )

                # =========================
                # CREATE SALE ITEM
                # =========================

                SaleItem.objects.create(
                    sale=sale,
                    product=product,
                    quantity=quantity,
                    unit_price=product.price,
                    unit_cost=product.cost_price
                )

                # =========================
                # STOCK AUTO DECREASE
                # =========================

                product.stock -= quantity
                product.save()

            return redirect(
                'invoice',
                pk=sale.pk
            )

    return render(
        request,
        'inventory/sale_form.html',
        {
            'form': form
        }
    )


# ===============================
# INVOICE
# ===============================

@login_required
def invoice(request, pk):

    sale = get_object_or_404(
        Sale,
        pk=pk
    )

    return render(
        request,
        'inventory/invoice.html',
        {
            'sale': sale
        }
    )


# ===============================
# REPORTS
# ===============================

@login_required
def reports(request):

    # =========================
    # DAILY SALES REPORT
    # =========================

    daily_sales = (
        Sale.objects
        .annotate(
            day=TruncDate('sale_date')
        )
        .values('day')
        .annotate(
            revenue=Sum('total_amount'),
            profit=Sum('total_profit'),
            orders=Count('id')
        )
        .order_by('-day')
    )

    # =========================
    # MONTHLY SALES REPORT
    # =========================

    monthly_sales = (
        Sale.objects
        .annotate(
            month=TruncMonth('sale_date')
        )
        .values('month')
        .annotate(
            revenue=Sum('total_amount'),
            profit=Sum('total_profit'),
            orders=Count('id')
        )
        .order_by('-month')
    )

    return render(
        request,
        'inventory/reports.html',
        {
            'daily_sales': daily_sales,
            'monthly_sales': monthly_sales,
        }
    )