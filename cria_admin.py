import os
import django

# Configura o Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'advocacia.settings')
django.setup()

from django.contrib.auth.models import User

def criar_superusuario():
    username = 'admin'
    password = 'admin'
    email = 'admin@example.com'

    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username, email, password)
        print(f"Superusuário criado: {username} / {password}")
    else:
        print(f"O usuário '{username}' já existe.")

if __name__ == "__main__":
    criar_superusuario()
