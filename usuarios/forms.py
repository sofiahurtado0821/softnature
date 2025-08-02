from django import forms
from .models import Usuario
from django.contrib.auth.hashers import make_password

class UsuarioCreationForm(forms.ModelForm):
    password1 = forms.CharField(label='Contraseña', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirmar contraseña', widget=forms.PasswordInput)

    class Meta:
        model = Usuario
        fields = ('nombre', 'email', 'numTelefono')

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Las contraseñas no coinciden")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.clave = make_password(self.cleaned_data["password1"])  # Encripta contraseña
        user.rol = 'cliente'  # 👈 Asigna el rol por defecto
        if commit:
            user.save()
        return user

class LoginForm(forms.Form):
    nombre = forms.CharField(label="Nombre", max_length=100)
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput()
    )

class EditarPerfilForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['nombre', 'email', 'numTelefono']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'numTelefono': forms.TextInput(attrs={'class': 'form-control'}),
        }
