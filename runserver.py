import os
import sys
import traceback
from django.core.management import execute_from_command_line

def main():
    try:
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))

        os.environ['BASE_DIR'] = base_dir
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "advocacia.settings")

        print(f"[INFO] Base do projeto: {base_dir}")
        print("[INFO] Aplicando migrations...")
        execute_from_command_line(["manage.py", "makemigrations"])
        execute_from_command_line(["manage.py", "migrate"])

        print("[INFO] Iniciando servidor Django em 0.0.0.0:8000 (sem autoreload)")
        execute_from_command_line([
            "manage.py", "runserver", "0.0.0.0:8000", "--noreload"
        ])

    except Exception:
        print("[ERRO] Ocorreu um problema ao iniciar o servidor:")
        traceback.print_exc()
    finally:
        input("Pressione Enter para sair...")

if __name__ == "__main__":
    main()
