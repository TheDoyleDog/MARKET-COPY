# -*- coding: utf-8 -*-
"""
Vistas para el sistema de gestión de productos
Incluye CRUD de productos, gestión de alertas e historial
"""

from django.shortcuts import render, redirect
from django.http import Http404
from django.contrib import messages
from .services import ProductoService, AlertaService, HistorialService

# ==================== VISTAS DE PRODUCTOS ====================

def productos_list(request):
    """Vista para listar todos los productos"""
    productos = ProductoService.obtener_todos()
    return render(request, 'productos_list.html', {
        'productos': productos,
        'titulo': 'Lista de Productos'
    })

def producto_form(request, producto_id=None):
    """Vista para crear o editar un producto"""
    producto = None
    
    # Si se proporciona un ID, estamos editando
    if producto_id:
        producto = ProductoService.obtener_por_id(int(producto_id))
        if not producto:
            raise Http404("Producto no encontrado")
    
    if request.method == 'POST':
        # Obtener datos del formulario
        nombre = request.POST.get('nombre', '').strip()
        precio = request.POST.get('precio', '')
        stock = request.POST.get('stock', '')
        cantidad_minima = request.POST.get('cantidad_minima', '')
        
        # Validaciones básicas
        if not nombre:
            messages.error(request, 'El nombre del producto es obligatorio')
        elif not precio or float(precio) <= 0:
            messages.error(request, 'El precio debe ser mayor a 0')
        elif not stock or int(stock) < 0:
            messages.error(request, 'El stock no puede ser negativo')
        elif not cantidad_minima or int(cantidad_minima) < 0:
            messages.error(request, 'La cantidad mínima no puede ser negativa')
        else:
            try:
                if producto_id:
                    # Actualizar producto existente
                    ProductoService.actualizar(int(producto_id), nombre, precio, stock, cantidad_minima)
                    messages.success(request, f'Producto "{nombre}" actualizado correctamente')
                else:
                    # Crear nuevo producto
                    ProductoService.crear(nombre, precio, stock, cantidad_minima)
                    messages.success(request, f'Producto "{nombre}" creado correctamente')
                
                return redirect('productos_list')
            
            except ValueError as e:
                messages.error(request, 'Error en los datos ingresados. Verifique los valores numéricos.')
            except Exception as e:
                messages.error(request, f'Error al guardar el producto: {str(e)}')
    
    return render(request, 'producto_form.html', {
        'producto': producto,
        'titulo': 'Editar Producto' if producto else 'Nuevo Producto'
    })

def producto_eliminar(request, producto_id):
    """Vista para eliminar un producto"""
    producto = ProductoService.obtener_por_id(int(producto_id))
    if not producto:
        raise Http404("Producto no encontrado")
    
    if request.method == 'POST':
        nombre_producto = producto['nombre']
        ProductoService.eliminar(int(producto_id))
        messages.success(request, f'Producto "{nombre_producto}" eliminado correctamente')
        return redirect('productos_list')
    
    return render(request, 'producto_confirmar_eliminar.html', {
        'producto': producto,
        'titulo': 'Eliminar Producto'
    })

# ==================== VISTAS DE ALERTAS ====================

def alertas_list(request):
    """Vista para listar todas las alertas activas"""
    alertas = AlertaService.obtener_todas()
    
    # Enriquecer alertas con información del producto
    alertas_enriquecidas = []
    for alerta in alertas:
        producto = ProductoService.obtener_por_id(alerta['producto_id'])
        alerta_enriquecida = alerta.copy()
        alerta_enriquecida['producto'] = producto
        alertas_enriquecidas.append(alerta_enriquecida)
    
    return render(request, 'alertas_list.html', {
        'alertas': alertas_enriquecidas,
        'titulo': 'Alertas Activas'
    })

def alerta_desactivar(request, alerta_id):
    """Vista para desactivar una alerta"""
    alerta = AlertaService.obtener_por_id(int(alerta_id))
    if not alerta:
        raise Http404("Alerta no encontrada")
    
    if request.method == 'POST':
        AlertaService.desactivar_alerta(int(alerta_id))
        messages.success(request, 'Alerta desactivada correctamente')
        return redirect('alertas_list')
    
    producto = ProductoService.obtener_por_id(alerta['producto_id'])
    return render(request, 'alerta_confirmar_desactivar.html', {
        'alerta': alerta,
        'producto': producto,
        'titulo': 'Desactivar Alerta'
    })

# ==================== VISTAS DE HISTORIAL ====================

def historial_list(request):
    """Vista para listar todo el historial de alertas"""
    historial = HistorialService.obtener_todo()
    
    # Enriquecer historial con información del producto
    historial_enriquecido = []
    for entrada in historial:
        producto = ProductoService.obtener_por_id(entrada['producto_id'])
        entrada_enriquecida = entrada.copy()
        entrada_enriquecida['producto'] = producto
        historial_enriquecido.append(entrada_enriquecida)
    
    return render(request, 'historial_list.html', {
        'historial': historial_enriquecido,
        'titulo': 'Historial de Alertas'
    })

# ==================== VISTA PRINCIPAL ====================

def index(request):
    """Vista principal del sistema"""
    # Obtener estadísticas generales
    total_productos = len(ProductoService.obtener_todos())
    alertas_activas = len(AlertaService.obtener_todas())
    total_historial = len(HistorialService.obtener_todo())
    
    # Productos con stock bajo
    productos_stock_bajo = []
    for producto in ProductoService.obtener_todos():
        if producto['stock'] < producto['cantidad_minima']:
            productos_stock_bajo.append(producto)
    
    return render(request, 'index.html', {
        'total_productos': total_productos,
        'alertas_activas': alertas_activas,
        'total_historial': total_historial,
        'productos_stock_bajo': productos_stock_bajo,
        'titulo': 'Dashboard - Sistema de Gestión'
    })
