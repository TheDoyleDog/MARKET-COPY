# -*- coding: utf-8 -*-
"""
URLs para la aplicación Tienda
Define las rutas para todas las funcionalidades del sistema
"""

from django.urls import path
from . import views

urlpatterns = [
    # Página principal
    path('', views.index, name='index'),
    
    # URLs para productos
    path('productos/', views.productos_list, name='productos_list'),
    path('productos/nuevo/', views.producto_form, name='producto_nuevo'),
    path('productos/editar/<int:producto_id>/', views.producto_form, name='producto_editar'),
    path('productos/eliminar/<int:producto_id>/', views.producto_eliminar, name='producto_eliminar'),
    
    # URLs para alertas
    path('alertas/', views.alertas_list, name='alertas_list'),
    path('alertas/desactivar/<int:alerta_id>/', views.alerta_desactivar, name='alerta_desactivar'),
    
    # URLs para historial
    path('historial/', views.historial_list, name='historial_list'),
]

