from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Usuario(models.Model):
    ROLES = (
        ('admin', 'Administrador'),
        ('cliente', 'Cliente'),
    )

    nombre = models.CharField(max_length=150, unique=True)
    clave = models.CharField(max_length=90)
    email = models.EmailField(max_length=60, unique=True)
    numTelefono = models.CharField(max_length=10)
    rol = models.CharField(max_length=20, choices=ROLES, default='cliente')  # 👈 Solo admin y cliente
    activo = models.BooleanField(default=True)  # Estado del usuario

    def __str__(self):
        return self.nombre

class Pedido(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length= 30, choices=[
        ('pendiente','Pendiente'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
    ])

    def __str__(self):
        return f"Pedido #{self.id} de {self.usuario.username}"
    
        