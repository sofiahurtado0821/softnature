from django.urls import path
from . import views

app_name = 'productos'

urlpatterns = [
    path('', views.productos_view, name="producto"),
    path('gstproduct/', views.registerProducts, name="listProduc"),
    path('agregar/<int:producto_id>/', views.agregarAlCarrito, name="agregar"),
    path('restar/<int:producto_id>/', views.restar_producto, name='restar'),
    path('limpiar/', views.limpiar, name="limpiar"),
    path('agregar/', views.agregar_producto, name='agregar_producto'),
    path('editar/<int:id>/', views.editar_producto, name='editar_producto'),
    path('eliminar/<int:id>/', views.eliminar_producto, name='eliminar_producto'),
    path('list_produc/', views.list_product, name='list_product'),
    path('checkout/', views.checkout, name='checkout'),
    path('categoria/<int:categoria_id>/', views.productos_por_categoria, name='productos_por_categoria'),
    path('checkout/', views.checkout, name='checkout'),
    path('exportar_excel/', views.exportar_inventario_excel, name='exportar_excel'),
    path('activar/<int:id>/', views.activar_producto, name='activar_producto'),
    path('inactivar/<int:id>/', views.inactivar_producto, name='inactivar_producto'),
    path('guardar-calificacion/', views.guardar_calificacion, name='guardar_calificacion'),
    path('correctamente/', views.correctamente, name='guardar_calificacion')



]
