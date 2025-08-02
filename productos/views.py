from django.shortcuts import render,  get_object_or_404, redirect
from .forms import registerProduc
from .models import Producto, Category
from .forms import Carrito
from django.urls import reverse
from .forms import ProductoForm
from django.db.models import Q
import openpyxl
from django.http import HttpResponse
from .models import Servicio, Calificacion
from usuarios.models import Usuario 



# Create your views here.

def productos(request):
    products = Producto.objects.all()
    return render(request, 'productos/producto.html', {'products': products})

def list_produc(request):
    return render(request, 'productos/list_produc.html')


def registerProducts(request):
    productos = Producto.objects.all()
    form = ProductoForm()  # 👈 Aquí se usa el formulario corregido

    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('productos:listProduc')

    return render(request, 'productos/list_produc.html', {
        'form': form,
        'productos': productos
    })


def list_product(request):
    productos = Producto.objects.all()
    return render(request, 'productos/list_produc.html', {'productos': productos}) 
def producto(request):
    # Obtiene el ID del usuario guardado en la sesión (si existe)
    usuario_id = request.session.get('usuario_id')  # Obtiene la sesión

    # Retorna la plantilla 'producto.html' y le pasa la variable 'usuario_id'
    # Esto permite saber si el usuario está logueado o no en el HTML
    return render(request, "todo/producto.html", {"usuario_id": usuario_id})


def productos_view(request, categoria_id=None):
    # Obtener parámetro de búsqueda
    buscar = request.GET.get('q', '')  # 'q' es el nombre del input en el form
    
    # Si se pasa un categoria_id, filtrar por esa categoría
    if categoria_id:
        try:
            categoria = Category.objects.get(id=categoria_id)
            productos = Producto.objects.filter(categoria=categoria)
        except Category.DoesNotExist:
            productos = Producto.objects.all()
            categoria = None
    else:
        productos = Producto.objects.all()
        categoria = None
    
    # Aplicar filtro de búsqueda si existe
    if buscar:
        productos = productos.filter(
            Q(nombProduc__icontains=buscar) |
            Q(descripcion__icontains=buscar)
        )
    
    usuario_id = request.session.get('usuario_id')
    carrito = request.session.get('carrito', {})
    items = []
    subtotal = 0
    total_cantidad = 0
    
    # Procesar items del carrito
    for key, value in carrito.items():
        if not isinstance(value, dict):
            continue
        
        cantidad = int(value.get("cantidad", 0))
        precio = float(value.get("precio", 0))
        nombre = value.get("nombProduc", "Sin nombre")
        precio_total = cantidad * precio
        
        subtotal += precio_total
        total_cantidad += cantidad
        
        items.append({
            "producto_id": key,
            "producto": nombre,
            "cantidad": cantidad,
            "precio_unitario": precio,
            "precio_total": precio_total
        })
    
    # Calcular IVA y total
    iva = subtotal * 0.19
    total = subtotal + iva
    
    # Obtener todas las categorías para el menú
    categorias = Category.objects.all()
    
    return render(request, 'productos/producto.html', {
        'products': productos,
        'usuario_id': usuario_id,
        'carrito': items,
        'subtotal': round(subtotal, 2),
        'iva': round(iva, 2),
        'total': round(total, 2),
        'total_cantidad': total_cantidad,
        'categorias': categorias,
        'categoria_actual': categoria,
        'buscar': buscar,  # Pasar el término de búsqueda al template
    })


def agregarAlCarrito(request, producto_id):
    if not request.session.get('usuario_id'):
        return redirect(f"{reverse('usuarios:login')}?next={request.path}")

    carrito = request.session.get('carrito', {})
    producto = Producto.objects.get(id=producto_id)
    producto_id_str = str(producto_id)

    if producto_id_str in carrito:
        carrito[producto_id_str]["cantidad"] += 1
    else:
        carrito[producto_id_str] = {
            "cantidad": 1,
            "precio": float(producto.precio),
            "nombProduc": producto.nombProduc
        }

    request.session['carrito'] = carrito
    request.session.modified = True
    return redirect("productos:producto")

def eliminar(request, producto_id):
    carrito = request.session.get('carrito', {})
    producto_id_str = str(producto_id)

    if producto_id_str in carrito:
        del carrito[producto_id_str]

    request.session['carrito'] = carrito
    request.session.modified = True
    return redirect("productos:producto")


def restar_producto(request, producto_id):
    carrito = request.session.get('carrito', {})
    producto_id_str = str(producto_id)

    if producto_id_str in carrito:
        if carrito[producto_id_str]["cantidad"] > 1:
            carrito[producto_id_str]["cantidad"] -= 1
        else:
            del carrito[producto_id_str]

    request.session['carrito'] = carrito
    request.session.modified = True
    return redirect("productos:producto")


def limpiar(request):
    request.session['carrito'] = {}
    request.session.modified = True
    return redirect("productos:producto")

def checkout(request):
    carrito = request.session.get("carrito", {})
    productos = []
    total = 0

    for item in carrito.values():
        nombre = item.get('nombProduc', 'Sin nombre')  # <- nombre del producto
        cantidad = int(item.get('cantidad', 0))
        precio = float(item.get('precio', 0))
        subtotal = precio * cantidad
        total += subtotal

        productos.append({
            'nombre': nombre,
            'cantidad': cantidad,
            'precio': precio,
            'subtotal': subtotal
        })

    return render(request, 'productos/checkout.html', {
        'productos': productos,
        'total': total
    })

def agregar_producto(request):
    form = ProductoForm(request.POST or None, request.FILES or None)
    productos = Producto.objects.all()

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('productos:agregar_producto')

    return render(request, 'productos/agregar_producto.html', {
        'form': form,
        'productos': productos
    })

def editar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('productos:list_product')  # Asegúrate que este nombre esté en tu urls.py
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'productos/editar_producto.html', {'form': form, 'producto': producto})

def eliminar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    producto.delete()
    return redirect('productos:list_product')  # Ajusta si tu URL se llama distinto
def productos_por_categoria(request, categoria_id):
    try:
        categoria = Category.objects.get(id=categoria_id)
        # IMPORTANTE: Aquí filtras los productos por la categoría seleccionada
        productos = Producto.objects.filter(Categoria=categoria)
    except Category.DoesNotExist:
        productos = Producto.objects.all()
        categoria = None
    
    # Código del carrito (igual que tu vista original)
    usuario_id = request.session.get('usuario_id')
    
    carrito = request.session.get('carrito', {})
    items = []
    total = 0
    
    for key, value in carrito.items():
        if not isinstance(value, dict):
            continue
            
        cantidad = int(value.get("cantidad", 0))
        precio = float(value.get("precio", 0))
        nombre = value.get("nombProduc", "Sin nombre")
        
        subtotal = precio * cantidad
        items.append({
            "producto": nombre,
            "cantidad": cantidad,
            "precio": precio,
            "subtotal": subtotal
        })
        total += subtotal
    
    categorias = Category.objects.all()
    
    return render(request, 'productos/producto.html', {
        'products': productos,  
        'usuario_id': usuario_id,
        'carrito': items,
        'total': total,
        'categorias': categorias,
        'categoria_actual': categoria,
    })



def exportar_inventario_excel(request):
    # Crear libro y hoja
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Inventario'

    # Encabezados
    ws.append(['Nombre', 'Descripción', 'Precio', 'Stock', 'Categoría'])

    # Agregar productos
    productos = Producto.objects.all()
    for producto in productos:
        ws.append([
            producto.nombProduc,
            producto.descripcion,
            float(producto.precio),
            producto.stock,
            str(producto.Categoria)
        ])

    # Crear respuesta
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=Inventario.xlsx'
    wb.save(response)
    return response

def activar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    producto.estado = True
    producto.save()
    return redirect('productos:listProduc')

def inactivar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    producto.estado = False
    producto.save()
    return redirect('productos:listProduc')


def guardar_calificacion(request):
    if request.method == 'POST':
        puntuacion_servicio = request.POST.get('puntuacion_servicio')
        puntuacion_productos = request.POST.get('puntuacion_productos')
        comentario = request.POST.get('comentario')
        servicio_id = request.POST.get('servicio_id')

        # ✅ Obtenemos el ID de la sesión (no el nombre)
        usuario_id = request.session.get('usuario_id')

        print("  Servicio:", servicio_id)
        print("  Usuario ID:", usuario_id)
        print("  P. servicio:", puntuacion_servicio)
        print("  P. producto:", puntuacion_productos)
        print("  Comentario:", comentario)

        # Validar que no haya campos vacíos
        if not all([puntuacion_servicio, puntuacion_productos, comentario, servicio_id, usuario_id]):
            return HttpResponse("❌ Faltan datos", status=400)

        try:
            servicio = Servicio.objects.get(id=servicio_id)
        except Servicio.DoesNotExist:
            return HttpResponse("❌ Servicio no encontrado", status=404)

        try:
            usuario_obj = Usuario.objects.get(id=usuario_id)
        except Usuario.DoesNotExist:
            return HttpResponse("❌ Usuario no encontrado", status=404)

        # Crear calificación
        Calificacion.objects.create(
            servicio=servicio,
            usuario=usuario_obj,
            puntuacion_servicio=int(puntuacion_servicio),
            puntuacion_productos=int(puntuacion_productos),
            comentario=comentario
        )

        return render (request, 'productos/correctamente.html')

def correctamente(request):
    return render (request, 'productos/correctamente.html')