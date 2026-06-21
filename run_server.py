import os
from dotenv import load_dotenv
from werkzeug.serving import run_simple
from core.wsgi_dispatcher import IntegraOneApp

# Cargar variables del .env
load_dotenv()


def main():
    # Inicializar la aplicación central
    app = IntegraOneApp()

    port = int(os.getenv('SERVER_PORT', 5000))
    host = '127.0.0.1'

    print(f"[*] Iniciando IntegraOne Server en http://{host}:{port}")
    print("[*] Presiona CTRL+C para detener")

    # Levantar el servidor WSGI
    run_simple(
        hostname=host,
        port=port,
        application=app,
        use_debugger=True,  # Muestra errores detallados en el navegador
        use_reloader=False  # Reinicia el servidor al guardar un archivo
    )


if __name__ == '__main__':
    main()