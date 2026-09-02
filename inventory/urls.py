from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [

    # =========================
    # REGISTER
    # =========================

    path(
        'register/',
        views.register,
        name='register'
    ),

    # =========================
    # LOGIN / LOGOUT
    # =========================

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    # =========================
    # DASHBOARD
    # =========================

    path(
        '',
        views.dashboard,
        name='dashboard'
    ),

    # =========================
    # PRODUCTS
    # =========================

    path(
        'products/',
        views.product_list,
        name='product_list'
    ),

    path(
        'products/add/',
        views.product_add,
        name='product_add'
    ),

    path(
        'products/<int:pk>/edit/',
        views.product_edit,
        name='product_edit'
    ),

    path(
        'products/<int:pk>/delete/',
        views.product_delete,
        name='product_delete'
    ),

    # =========================
    # CUSTOMERS
    # =========================

    path(
        'customers/',
        views.customer_list,
        name='customer_list'
    ),

    path(
        'customers/add/',
        views.customer_add,
        name='customer_add'
    ),

    path(
        'customers/<int:pk>/edit/',
        views.customer_edit,
        name='customer_edit'
    ),

    path(
        'customers/<int:pk>/delete/',
        views.customer_delete,
        name='customer_delete'
    ),

    # =========================
    # SALES
    # =========================

    path(
        'sales/',
        views.sale_list,
        name='sale_list'
    ),

    path(
        'sales/create/',
        views.sale_create,
        name='sale_create'
    ),

    path(
        'invoice/<int:pk>/',
        views.invoice,
        name='invoice'
    ),

    # =========================
    # REPORTS
    # =========================

    path(
        'reports/',
        views.reports,
        name='reports'
    ),

]