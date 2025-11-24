# tienda/views.py
import locale
import json 
from datetime import datetime, time

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.urls import reverse_lazy
from django.utils import timezone
from django.db.models import Sum

# Importar modelos
from .models import Venta, Producto, Categoria, Proveedor, Cliente, PerfilUsuario

# Importar formularios
from .forms import (
    CustomLoginForm,
    ProductoForm,
    CategoriaForm,
    ProveedorForm,
    VentaForm,
    ClienteForm
)

# ============ DECORADOR PERSONALIZADO PARA PERMISOS POR ROL ============
def rol_requerido(*roles_permitidos):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Debes iniciar sesión para acceder.')
                return redirect('login')

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            tiene_permiso = False
            try:
                perfil = getattr(request.user, 'perfil', None)
                roles_limpios = [r.lower() for r in roles_permitidos]
                
                if perfil and perfil.rol.lower() in roles_limpios:
                    tiene_permiso = True
            except Exception as e:
                print(f"Error verificando rol: {e}")
                pass

            if tiene_permiso:
                return view_func(request, *args, **kwargs)
            else:
                roles_texto = ', '.join([r.capitalize() for r in roles_permitidos])
                messages.error(request, f'⚠️ Acceso denegado. Rol requerido: {roles_texto}')
                return redirect('home')

        return _wrapped_view
    return decorator


# ============ LOGIN / LOGOUT ============
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST) 
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenido {username}!')
                return redirect('home')
            else:
                messages.error(request, 'Usuario o contraseña incorrectos.')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = CustomLoginForm() 

    return render(request, 'tienda/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente.')
    return redirect('login')


# ============ HOME ============
@login_required
def home(request):
    total_productos = Producto.objects.count()
    total_categorias = Categoria.objects.count()
    total_proveedores = Proveedor.objects.count()
    total_clientes = Cliente.objects.count()
    productos_recientes = Producto.objects.all().order_by('-id')[:5]

    hoy = timezone.now()
    inicio_dia = hoy.replace(hour=0, minute=0, second=0, microsecond=0)
    fin_dia = hoy.replace(hour=23, minute=59, second=59, microsecond=999999)

    ventas_hoy = Venta.objects.filter(fecha_venta__range=(inicio_dia, fin_dia))
    total_ventas_hoy = ventas_hoy.aggregate(total=Sum('total'))['total'] or 0

    context = {
        'total_productos': total_productos,
        'total_categorias': total_categorias,
        'total_proveedores': total_proveedores,
        'total_clientes': total_clientes,
        'productos_recientes': productos_recientes,
        'total_ventas_hoy': total_ventas_hoy,
    }
    return render(request, 'tienda/home.html', context)


# ============ CRUD PRODUCTOS ============
@login_required
def producto_lista(request):
    productos = Producto.objects.all()
    return render(request, 'tienda/producto_lista.html', {'productos': productos})

@login_required
@rol_requerido('administrador', 'gerente')
def producto_crear(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Producto creado exitosamente.')
            return redirect('producto_lista')
    else:
        form = ProductoForm()
    return render(request, 'tienda/producto_form.html', {'form': form, 'titulo': 'Crear producto'})

@login_required
@rol_requerido('administrador', 'gerente')
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Producto actualizado exitosamente.')
            return redirect('producto_lista')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'tienda/producto_form.html', {'form': form, 'titulo': 'Editar producto'})

@login_required
@rol_requerido('administrador')
def producto_eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, '🗑️ Producto eliminado exitosamente.')
        return redirect('producto_lista')
    return render(request, 'tienda/producto_confirm_delete.html', {'producto': producto})


# ============ CRUD CATEGORÍAS ============
@login_required
def categoria_lista(request):
    categorias = Categoria.objects.all()
    return render(request, 'tienda/categoria_lista.html', {'categorias': categorias})

@login_required
@rol_requerido('gerente', 'administrador')
def categoria_crear(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada exitosamente.')
            return redirect('categoria_lista')
    else:
        form = CategoriaForm()
    return render(request, 'tienda/categoria_form.html', {'form': form, 'accion': 'Crear'})

@login_required
@rol_requerido('gerente', 'administrador')
def categoria_editar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada exitosamente.')
            return redirect('categoria_lista')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'tienda/categoria_form.html', {'form': form, 'accion': 'Editar'})

@login_required
@rol_requerido('administrador')
def categoria_eliminar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada exitosamente.')
        return redirect('categoria_lista')
    return render(request, 'tienda/categoria_confirm_delete.html', {'categoria': categoria})


# ============ CRUD PROVEEDORES ============
@login_required
@rol_requerido('gerente', 'administrador')
def proveedor_lista(request):
    proveedores = Proveedor.objects.all()
    return render(request, 'tienda/proveedor_lista.html', {'proveedores': proveedores})

@login_required
@rol_requerido('gerente', 'administrador')
def proveedor_crear(request):
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor creado exitosamente.')
            return redirect('proveedor_lista')
    else:
        form = ProveedorForm()
    return render(request, 'tienda/proveedor_form.html', {'form': form, 'accion': 'Crear'})

@login_required
@rol_requerido('gerente', 'administrador')
def proveedor_editar(request, pk):
    proveedor = get_object_or_404(Proveedor, pk=pk)
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor actualizado exitosamente.')
            return redirect('proveedor_lista')
    else:
        form = ProveedorForm(instance=proveedor)
    return render(request, 'tienda/proveedor_form.html', {'form': form, 'accion': 'Editar'})

@login_required
@rol_requerido('administrador')
def proveedor_eliminar(request, pk):
    proveedor = get_object_or_404(Proveedor, pk=pk)
    if request.method == 'POST':
        proveedor.delete()
        messages.success(request, 'Proveedor eliminado exitosamente.')
        return redirect('proveedor_lista')
    return render(request, 'tienda/proveedor_confirm_delete.html', {'proveedor': proveedor})


# ============ CRUD CLIENTES ============
@login_required
def cliente_lista(request):
    clientes = Cliente.objects.all()
    return render(request, 'tienda/cliente_lista.html', {'clientes': clientes})

@login_required
@rol_requerido('administrador', 'gerente') 
def cliente_crear(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente creado exitosamente.')
            return redirect('cliente_lista')
    else:
        form = ClienteForm()
    return render(request, 'tienda/cliente_form.html', {'form': form, 'accion': 'Crear'})

@login_required
@rol_requerido('administrador', 'gerente')
def cliente_editar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado exitosamente.')
            return redirect('cliente_lista')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'tienda/cliente_form.html', {'form': form, 'accion': 'Editar'})

@login_required
@rol_requerido('administrador') 
def cliente_eliminar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente eliminado exitosamente.')
        return redirect('cliente_lista')
    return render(request, 'tienda/cliente_confirm_delete.html', {'cliente': cliente})


# ============ REPORTE DE VENTAS ============
@login_required
@rol_requerido('gerente', 'administrador', 'vendedor')
def ventas_lista(request):
    hoy = timezone.now()
    
    try:
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')
    except locale.Error:
        try:
            locale.setlocale(locale.LC_TIME, 'es_MX.UTF-8')
        except locale.Error:
            pass 

    fecha_formateada = hoy.strftime('%A, %d %B %Y').capitalize()
    
    inicio_dia = hoy.replace(hour=0, minute=0, second=0, microsecond=0)
    fin_dia = hoy.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    ventas_hoy = Venta.objects.filter(fecha_venta__range=(inicio_dia, fin_dia))
    
    total_ventas = sum([v.total for v in ventas_hoy]) 
    num_ventas = ventas_hoy.count()
    promedio_venta = total_ventas / num_ventas if num_ventas > 0 else 0
    
    context = {
        'fecha_formateada': fecha_formateada,
        'ventas_hoy': ventas_hoy,
        'total_ventas': total_ventas,
        'num_ventas': num_ventas,
        'promedio_venta': promedio_venta,
    }
    return render(request, 'tienda/ventas_hoy_lista.html', context)


# ============ AÑADIR VENTAS CRUD ============
@login_required
@rol_requerido('administrador', 'gerente')
def venta_crear(request):
    if request.method == 'POST':
        form = VentaForm(request.POST)
        if form.is_valid():
            venta = form.save(commit=False)
            venta.vendido_por = request.user 
            
            producto_seleccionado = form.cleaned_data['producto']
            cantidad = form.cleaned_data['cantidad']

            if producto_seleccionado.stock >= cantidad:
                producto_seleccionado.stock -= cantidad
                producto_seleccionado.save()
                venta.save()
                messages.success(request, '¡Venta registrada y stock actualizado!')
                # AQUÍ: Redirigimos al nombre que está en urls.py
                return redirect('ventas_hoy_lista') 
            else:
                messages.error(request, f'Error: Solo quedan {producto_seleccionado.stock} unidades.')
        else:
            messages.error(request, "Error en el formulario. Revisa los campos.")
    else:
        form = VentaForm()

    productos_disponibles = Producto.objects.filter(stock__gt=0)
    precios_dict = {p.id: float(p.precio_venta) for p in productos_disponibles}
    
    context = {
        'form': form,
        'titulo': 'Registrar Nueva Venta',
        'precios_json': json.dumps(precios_dict) 
    }
    
    return render(request, 'tienda/venta_form.html', context)