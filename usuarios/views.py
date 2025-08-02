from django.shortcuts import render, redirect
from .models import Usuario
from productos.models import Producto, Calificacion
from .forms import LoginForm, UsuarioCreationForm
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from .forms import EditarPerfilForm
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
import csv
from .models import Pedido


# Create your views here.

def register(request):
    return render(request, 'usuarios/register.html')

def nosotros(request):
    return render(request, 'usuarios/nosotros.html')

def contacto(request):
    return render(request,"usuarios/contacto.html")

def index(request):
    return render(request,"usuarios/index.html")

def dashboard(request):
    return render(request,"usuarios/dashboard.html")

def gstUsuarios(request):
    usuarios = Usuario.objects.all()
    return render(request,"usuarios/gstUsuarios.html", {'usuarios': usuarios})

def loginAdm(request):
    return render(request, "usuarios/loginAdm.html")


def register_view(request):
    mensaje = ""
    if request.method == "POST":
        form = UsuarioCreationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            if Usuario.objects.filter(email=email).exists():
                mensaje = "Este email ya ha sido registrado"
            else:
                nuevo_usuario = form.save()  # Ya encripta la contraseña
                print("🟢 Usuario creado con éxito.")
                return redirect('usuarios:login')  # 👈 REDIRECCIÓN FUNCIONAL
    else:
        form = UsuarioCreationForm()
    
    return render(request, "usuarios/register.html", {
        "form": form,
        "mensaje": mensaje
    })
def login_view(request):
    mensaje = ""
    next_url = request.GET.get('next')

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            nombre = form.cleaned_data['nombre']
            clave = form.cleaned_data['password']

            user = Usuario.objects.filter(nombre=nombre).first()
            if user is None:
                mensaje = "Nombre de usuario no registrado"
            elif not check_password(clave, user.clave):
                mensaje = "Contraseña incorrecta"
            elif user.rol != "cliente":
                mensaje = "Este acceso es solo para usuarios cliente"
            else:
                request.session['usuario_id'] = user.id
                request.session['nombre'] = user.nombre
                print("Usuario autenticado:", request.session.get('usuario_id'))

                return redirect(next_url or 'productos:producto')
    else:
        form = LoginForm()

    return render(request, 'usuarios/login.html', {
        'form': form,
        'mensaje': mensaje
    })


def loginAdmin(request):
    mensaje = ""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            nombre = form.cleaned_data['nombre']
            clave = form.cleaned_data['password']  # ✅ CORRECTO: el campo del form se llama 'password'

            user = Usuario.objects.filter(nombre=nombre).first()
            if user is None:
                mensaje = "Usuario no encontrado"
            elif not check_password(clave, user.clave):
                mensaje = "Contraseña incorrecta"
            elif user.rol != "admin":
                mensaje = "No tienes permisos de administrador"
            else:
                request.session['usuario_id'] = user.id
                request.session['nombre'] = user.nombre
                return redirect('usuarios:dashboard')
    else:
        form = LoginForm()

    return render(request, 'usuarios/loginAdm.html', {'form': form, 'mensaje': mensaje})



def logout_view(request):
    # Borra todos los datos de la sesión, es decir, "cierra sesión"
    request.session.flush()  # Borra toda la sesión
    # Redirige al usuario a la vista de login después de cerrar sesión
    return redirect('usuarios:login')
# views.py


def editar_perfil(request):
    usuario_id = request.session.get('usuario_id')

    if not usuario_id:
        return redirect('usuarios:login')  # Si no ha iniciado sesión

    user = Usuario.objects.get(id=usuario_id)

    if request.method == 'POST':
        form = EditarPerfilForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Perfil actualizado correctamente.")
            return redirect('usuarios:editar_perfil')  # Redirige para mostrar el mensaje en la misma página
    else:
        form = EditarPerfilForm(instance=user)

    return render(request, 'usuarios/editar_perfil.html', {'form': form})


def mis_pedidos(request):
    return render(request, 'usuarios/mis_pedidos.html')

def cambiar_estado_usuario(request, usuario_id):
    usuario = get_object_or_404(Usuario, id=usuario_id)
    usuario.activo = not usuario.activo
    usuario.save()
    return redirect('usuarios:gstUsuarios')  # Cambia si tu ruta tiene otro nombre


def agregar_usuario(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        correo = request.POST.get('correo')
        telefono = request.POST.get('numTelefono')
        rol = request.POST.get('rol')

        Usuario.objects.create(
            nombre=nombre,
            email=correo,
            numTelefono=telefono,
            rol=rol,
            activo=True
        )
        return redirect('usuarios:gstUsuarios')

def informe_calificaciones(request):
    calificaciones = Calificacion.objects.select_related('usuario', 'servicio').all()

    tipo = request.GET.get('tipo')
    desde = request.GET.get('desde')
    hasta = request.GET.get('hasta')

    if tipo:
        calificaciones = calificaciones.filter(servicio__tipo=tipo)

    if desde:
        calificaciones = calificaciones.filter(fecha_creacion__gte=desde)

    if hasta:
        calificaciones = calificaciones.filter(fecha_creacion__lte=hasta)

    # Exportar a Excel
    if request.GET.get('exportar') == 'excel':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="calificaciones.csv"'

        writer = csv.writer(response)
        writer.writerow(['Usuario', 'Puntuación', 'Comentario', 'Tipo de Servicio', 'Fecha'])

        for c in calificaciones:
            writer.writerow([
                c.usuario.username if c.usuario else 'Anónimo',
                f"{c.puntuacion_servicio} / {c.puntuacion_productos}",
                c.comentario,
                c.fecha_creacion.strftime('%Y-%m-%d %H:%M')
            ])

        return response

    return render(request, 'usuarios/informe_calificaciones.html', {
        'calificaciones': calificaciones
    })
    # Renderizar plantilla HTML con datos
    return render(request, 'usuarios/informe_calificaciones.html', {
        'calificaciones': calificaciones
    })
def mis_pedidos(request):
    usuario_id = request.session.get('usuario_id')

    if not usuario_id:
        return redirect('usuarios:login')

    usuario = Usuario.objects.get(id=usuario_id)
    pedidos = Pedido.objects.filter(usuario=usuario).order_by('-fecha_creacion')

    return render(request, 'usuarios/mis_pedidos.html', {'pedidos': pedidos})
