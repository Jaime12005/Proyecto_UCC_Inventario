from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .models import Product, Category
from .forms import ProductForm, CategoryForm
import csv
from django.db.models import Sum
import json


# -----------------------------
# PRODUCTOS
# -----------------------------
@login_required(login_url='login')
def product_list(request):
    search_query = request.GET.get('buscar', '')
    category_filter = request.GET.get('categoria', '')
    productos = Product.objects.all()

    if search_query:
        productos = productos.filter(name__icontains=search_query)
    if category_filter:
        productos = productos.filter(category__id=category_filter)

    categorias = Category.objects.all()

    context = {
        'productos': productos,
        'categorias': categorias,
        'search_query': search_query,
        'category_filter': category_filter,
    }
    return render(request, 'productos/product_list.html', context)


@login_required(login_url='login')
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado correctamente')
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'productos/product_form.html', {'form': form, 'accion': 'Crear'})


@login_required(login_url='login')
def product_update(request, pk):
    producto = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado correctamente')
            return redirect('product_list')
    else:
        form = ProductForm(instance=producto)
    return render(request, 'productos/product_form.html', {'form': form, 'accion': 'Editar'})


@login_required(login_url='login')
def product_delete(request, pk):
    producto = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, 'Producto eliminado correctamente')
        return redirect('product_list')
    return render(request, 'productos/product_confirm_delete.html', {'producto': producto})


# -----------------------------
# CATEGORÍAS
# -----------------------------
@login_required(login_url='login')
def category_list(request):
    categorias = Category.objects.all()
    return render(request, 'categorias/category_list.html', {'categorias': categorias})


@login_required(login_url='login')
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada correctamente')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'categorias/category_form.html', {'form': form, 'accion': 'Crear'})


@login_required(login_url='login')
def category_update(request, pk):
    categoria = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada correctamente')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=categoria)
    return render(request, 'categorias/category_form.html', {'form': form, 'accion': 'Editar'})


@login_required(login_url='login')
def category_delete(request, pk):
    categoria = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada correctamente')
        return redirect('category_list')
    return render(request, 'categorias/category_confirm_delete.html', {'categoria': categoria})


# -----------------------------
# REPORTES
# -----------------------------
@login_required(login_url='login')
def product_report(request):
    """Descarga CSV con listado de productos"""
    productos = Product.objects.all()
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="reporte_productos.csv"'

    writer = csv.writer(response)
    writer.writerow(['SKU', 'Nombre', 'Categoría', 'Precio', 'Cantidad', 'Activo'])
    for p in productos:
        writer.writerow([p.sku, p.name, p.category, p.price, p.quantity, p.active])

    return response

@login_required(login_url='login')
def product_dashboard(request):
    """
    Muestra un gráfico (Chart.js) con stock total por categoría.
    """
    categorias = Category.objects.all().annotate(total_stock=Sum('products__quantity'))

    # 🧪 Prueba: imprime en consola lo que se está obteniendo
    print("=== DEBUG ===")
    for c in categorias:
        print(f"Categoría: {c.name} - Total: {c.total_stock}")

    labels = [c.name for c in categorias]
    data = [c.total_stock if c.total_stock is not None else 0 for c in categorias]

    context = {
        'labels': json.dumps(labels),
        'data': json.dumps(data),
    }
    return render(request, 'reportes/dashboard.html', context)



# -----------------------------
# AUTENTICACIÓN (LOGIN, LOGOUT, REGISTRO)
# -----------------------------
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User

def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenido {username}')
            return redirect('home')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')
            return redirect('login')
    return render(request, 'login.html')


def logout_user(request):
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente')
    return redirect('login')


def register_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, 'Las contraseñas no coinciden')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'El usuario ya existe')
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'El correo ya está en uso')
            return redirect('register')

        User.objects.create_user(username=username, email=email, password=password1)
        messages.success(request, 'Cuenta creada con éxito. Ahora puedes iniciar sesión')
        return redirect('login')

    return render(request, 'register.html')
