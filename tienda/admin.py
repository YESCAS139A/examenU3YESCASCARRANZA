# tienda/admin.py
from django.contrib import admin
from .models import Categoria, Producto, Proveedor, Cliente, PerfilUsuario, Venta

# ============ PERFIL DE USUARIO ============
@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ('user', 'rol', 'departamento', 'activo', 'fecha_contratacion')
    list_filter = ('rol', 'activo', 'departamento')
    search_fields = ('user__username', 'user__email', 'departamento')
    list_editable = ('rol', 'activo')
    ordering = ('-fecha_contratacion',)

# ============ CATEGORÍAS ============
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'fecha_creacion')
    search_fields = ('nombre',)
    list_filter = ('fecha_creacion',)
    ordering = ('nombre',)

# ============ PRODUCTOS ============
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'categoria', 'precio_venta', 'stock', 'activo', 'fecha_creacion')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('categoria', 'activo', 'fecha_creacion')
    list_editable = ('precio_venta', 'stock', 'activo')
    ordering = ('-fecha_creacion',)

# ============ PROVEEDORES ============
@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'contacto', 'telefono')
    search_fields = ('nombre', 'contacto')
    ordering = ('nombre',)

# ============ CLIENTES ============
@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'telefono')
    search_fields = ('nombre', 'telefono')
    ordering = ('nombre',)

# ============ VENTAS ============
@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ('id', 'fecha_venta', 'total', 'cliente', 'vendido_por')
    list_filter = ('fecha_venta', 'vendido_por')
    search_fields = ('cliente__nombre', 'cliente__apellido')
    ordering = ('-fecha_venta',)
    readonly_fields = ('fecha_venta',) # Para que no se pueda manipular la fecha fácilmente