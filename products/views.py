
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Q
from django.db import transaction
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from openpyxl import Workbook

from .models import Product, Category, StockMovement, Sale
from .forms import ProductForm
from .stock_forms import StockMovementForm
from .sale_forms import SaleForm


def is_manager(user):
    return user.is_authenticated and (
        user.is_superuser or user.is_staff
    )


def is_employee_or_manager(user):
    return user.is_authenticated and (
        is_manager(user)
        or user.groups.filter(name='Employees').exists()
    )


def manager_required(view_func):
    @wraps(view_func)
    @login_required
    def check_manager(request, *args, **kwargs):
        if not is_manager(request.user):
            messages.error(
                request,
                'عذرًا، ليس لديك صلاحية للوصول إلى هذه الصفحة.'
            )
            return redirect('dashboard')

        return view_func(request, *args, **kwargs)

    return check_manager


def employee_or_manager_required(view_func):
    @wraps(view_func)
    @login_required
    def check_employee(request, *args, **kwargs):
        if not is_employee_or_manager(request.user):
            messages.error(
                request,
                'هذا الحساب ليس لديه صلاحية استخدام هذه الصفحة.'
            )
            return redirect('dashboard')

        return view_func(request, *args, **kwargs)

    return check_employee


@employee_or_manager_required
def dashboard(request):
    search_query = request.GET.get('search', '')
    products = Product.objects.all().order_by('-created_at')

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(sku__icontains=search_query)
        )

    context = {
        'products': products[:10],
        'total_products': Product.objects.count(),
        'total_categories': Category.objects.count(),
        'total_quantity': Product.objects.aggregate(
            total=Sum('quantity')
        )['total'] or 0,
        'low_stock': Product.objects.filter(quantity__lte=5).count(),
        'search_query': search_query,
    }

    return render(request, 'products/dashboard.html', context)


@employee_or_manager_required
def all_products(request):
    products = Product.objects.all()

    sort_by = request.GET.get('sort', '-created_at')
    stock_filter = request.GET.get('stock', 'all')

    allowed_sort_options = [
        'name', '-name',
        'quantity', '-quantity',
        'created_at', '-created_at',
    ]

    if sort_by not in allowed_sort_options:
        sort_by = '-created_at'

    if stock_filter == 'low':
        products = products.filter(quantity__lte=5)
    elif stock_filter == 'available':
        products = products.filter(quantity__gt=5)

    products = products.order_by(sort_by)

    return render(request, 'products/all_products.html', {
        'products': products,
        'sort_by': sort_by,
        'stock_filter': stock_filter,
    })


@employee_or_manager_required
def search_suggestions(request):
    query = request.GET.get('q', '').strip()

    if len(query) < 2:
        return JsonResponse({'results': []})

    products = Product.objects.filter(
        Q(name__icontains=query) |
        Q(sku__icontains=query)
    )[:8]

    results = [
        {
            'name': product.name,
            'sku': product.sku,
        }
        for product in products
    ]

    return JsonResponse({'results': results})


@manager_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'تم إضافة المنتج بنجاح.')
            return redirect('dashboard')
    else:
        form = ProductForm()

    return render(request, 'products/product_form.html', {
        'form': form,
        'title': 'إضافة منتج جديد'
    })


@manager_required
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, 'تم تعديل المنتج بنجاح.')
            return redirect('dashboard')
    else:
        form = ProductForm(instance=product)

    return render(request, 'products/product_form.html', {
        'form': form,
        'title': 'تعديل المنتج'
    })


@manager_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        product.delete()
        messages.success(request, 'تم حذف المنتج بنجاح.')
        return redirect('dashboard')

    return render(request, 'products/product_confirm_delete.html', {
        'product': product
    })


@manager_required
def stock_movement(request):
    if request.method == 'POST':
        form = StockMovementForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                movement = form.save(commit=False)

                product = Product.objects.select_for_update().get(
                    pk=movement.product.pk
                )

                quantity_before = product.quantity

                if movement.movement_type == 'out':
                    if movement.quantity > quantity_before:
                        form.add_error(
                            'quantity',
                            'الكمية المطلوبة أكبر من الكمية المتاحة.'
                        )
                    else:
                        product.quantity -= movement.quantity
                else:
                    product.quantity += movement.quantity

                if not form.errors:
                    movement.product = product
                    movement.quantity_before = quantity_before
                    movement.quantity_after = product.quantity

                    product.save(update_fields=['quantity'])
                    movement.save()

                    messages.success(
                        request,
                        'تم تسجيل حركة المخزون بنجاح.'
                    )
                    return redirect('all_products')

    else:
        form = StockMovementForm()

    return render(request, 'products/stock_movement.html', {
        'form': form,
        'title': 'تسجيل حركة مخزون'
    })


@employee_or_manager_required
def create_sale(request):
    if request.method == 'POST':
        form = SaleForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                sale_data = form.save(commit=False)

                product = Product.objects.select_for_update().get(
                    pk=sale_data.product.pk
                )

                quantity_before = product.quantity

                if sale_data.quantity > quantity_before:
                    form.add_error(
                        'quantity',
                        'الكمية المطلوبة أكبر من الكمية المتاحة.'
                    )
                else:
                    quantity_sold = sale_data.quantity

                    sale_data.product = product
                    sale_data.selling_price = product.selling_price
                    sale_data.purchase_price = product.purchase_price
                    sale_data.total_amount = (
                        product.selling_price * quantity_sold
                    )
                    sale_data.total_profit = (
                        (product.selling_price - product.purchase_price)
                        * quantity_sold
                    )

                    product.quantity -= quantity_sold
                    product.save(update_fields=['quantity'])

                    sale_data.save()

                    StockMovement.objects.create(
                        product=product,
                        movement_type='out',
                        quantity=quantity_sold,
                        quantity_before=quantity_before,
                        quantity_after=product.quantity,
                        reason='بيع'
                    )

                    messages.success(
                        request,
                        'تم تسجيل البيع وتحديث المخزون بنجاح.'
                    )
                    return redirect('dashboard')

    else:
        form = SaleForm()

    return render(request, 'products/sale_form.html', {
        'form': form,
        'title': 'تسجيل عملية بيع'
    })


@manager_required
def sales_report(request):
    sales_data = Sale.objects.aggregate(
        total_sales=Sum('total_amount'),
        total_profit=Sum('total_profit'),
    )

    sales_count = Sale.objects.count()

    best_sellers = (
        Sale.objects.values('product__name')
        .annotate(
            total_quantity=Sum('quantity'),
            total_revenue=Sum('total_amount'),
        )
        .order_by('-total_quantity')[:10]
    )

    context = {
        'total_sales': sales_data['total_sales'] or 0,
        'total_profit': sales_data['total_profit'] or 0,
        'sales_count': sales_count,
        'best_sellers': best_sellers,
    }

    return render(
        request,
        'products/sales_report.html',
        context
    )


@manager_required
def export_products_excel(request):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'المنتجات'

    sheet.append([
        'اسم المنتج',
        'القسم',
        'كود المنتج',
        'الكمية',
        'سعر الشراء',
        'سعر البيع',
        'قيمة المخزون'
    ])

    products = Product.objects.select_related('category').all()

    for product in products:
        stock_value = product.quantity * product.purchase_price

        sheet.append([
            product.name,
            product.category.name if product.category else '',
            product.sku,
            product.quantity,
            float(product.purchase_price),
            float(product.selling_price),
            float(stock_value),
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="products.xlsx"'
    )

    workbook.save(response)

    return response
