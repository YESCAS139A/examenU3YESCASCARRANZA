# tienda/forms.py
from django import forms
from .models import Producto, Categoria, Proveedor, Cliente, Venta
from django.contrib.auth.forms import AuthenticationForm


# ============ FORMULARIO PARA PRODUCTOS ============
class ProductoForm(forms.ModelForm):
    """Formulario para crear y editar productos"""
    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'precio_venta', 'stock', 'categoria', 'proveedor', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el nombre del producto'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ingrese una descripción del producto'}),
            'precio_venta': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'placeholder': '0.00'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': '0'}),
            'categoria': forms.Select(attrs={'class': 'form-control'}),
            'proveedor': forms.Select(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'nombre': 'Nombre del Producto',
            'descripcion': 'Descripción',
            'precio_venta': 'Precio de Venta ($)',
            'stock': 'Cantidad en Stock',
            'categoria': 'Categoría',
            'proveedor': 'Proveedor',
            'activo': '¿Producto Activo?',
        }



# ============ FORMULARIO PARA CATEGORÍAS ============
class CategoriaForm(forms.ModelForm):
    """Formulario para crear y editar categorías"""
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el nombre de la categoría'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ingrese una descripción (opcional)'}),
        }
        labels = {'nombre': 'Nombre de la Categoría', 'descripcion': 'Descripción'}



# ============ FORMULARIO PARA PROVEEDORES ============
class ProveedorForm(forms.ModelForm):
    """Formulario para crear y editar proveedores"""
    class Meta:
        model = Proveedor
        fields = ['nombre', 'contacto', 'telefono','correo','direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del proveedor'}),
            'contacto': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Persona de contacto'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Número de teléfono'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ejemplo@correo.com'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dirección completa'}),
        }
        labels = {
            'nombre': 'Nombre del Proveedor',
            'contacto': 'Contacto',
            'telefono': 'Teléfono',
            'direccion': 'Dirección',
            'correo': 'Correo Electrónico',
        }


# ============ FORMULARIO PARA CLIENTES ============
class ClienteForm(forms.ModelForm):
    """Formulario para crear y editar clientes"""
    class Meta:
        model = Cliente
        fields = ['nombre', 'apellido', 'email', 'telefono', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del cliente'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido del cliente'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono de contacto'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Dirección de entrega'}),
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'email': 'Correo Electrónico',
            'telefono': 'Teléfono',
            'direccion': 'Dirección',
        }


# ============ FORMULARIO PARA VENTAS ============
class VentaForm(forms.ModelForm):
    """Formulario para crear y editar ventas"""
    
    # Campo extra para seleccionar producto (solo mostramos productos con stock > 0)
    producto = forms.ModelChoiceField(
        queryset=Producto.objects.filter(stock__gt=0),
        label="Producto en Stock",
        empty_label="--- Seleccione un Producto ---",
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'select-producto'})
    )
    
    # Campo extra para la cantidad
    cantidad = forms.IntegerField(
        min_value=1,
        initial=1,
        label="Cantidad",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'id': 'input-cantidad'})
    )

    class Meta:
        model = Venta
        fields = ['cliente', 'total']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-control'}),
            # El total es readonly porque lo calcula JavaScript
            'total': forms.NumberInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Total de la venta',
                'readonly': 'readonly',
                'id': 'input-total'
            }),
        }
        labels = {'cliente': 'Cliente', 'total': 'Total ($)'}


# ============ FORMULARIO LOG IN============
class CustomLoginForm(AuthenticationForm):
    """Formulario de inicio de sesión personalizado"""
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control', 
        'placeholder': 'Nombre de usuario'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control', 
        'placeholder': 'Contraseña'
    }))