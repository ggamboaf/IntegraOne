import os
import json
import mimetypes
from werkzeug.wrappers import Request, Response
from werkzeug.routing import Map, Rule
from werkzeug.exceptions import HTTPException
from core.orm.registry import Registry


class IntegraOneApp:
    def __init__(self):
        # Enrutamiento Dinámico para la API
        self.url_map = Map([
            Rule('/api/v1/dataset/<action>', endpoint='dataset_action')
        ])

        self.registry = Registry()
        self.registry.load_models()

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.static_folder = os.path.join(base_dir, 'frontend', 'dist')

        print("[*] Framework IntegraOne listo y escuchando peticiones.")
        print(f"[*] Sirviendo frontend desde: {self.static_folder}")

    def dispatch_request(self, request):
        # ==========================================
        # 1. INTERCEPTOR DE SEGURIDAD (CORS PREFLIGHT)
        # ==========================================
        # Cuando React (Vite) pregunta si puede conectarse, le decimos que SÍ.
        if request.method == 'OPTIONS':
            return Response(
                status=200,
                headers={
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type, X-Session-Id',
                    'Access-Control-Allow-Methods': 'POST, GET, OPTIONS'
                }
            )

        # ==========================================
        # 2. ENRUTAMIENTO DE LA API (ORM)
        # ==========================================
        if request.path.startswith('/api/'):
            adapter = self.url_map.bind_to_environ(request.environ)
            try:
                endpoint, values = adapter.match()
                if endpoint == 'dataset_action':
                    return self.handle_dataset(request, values['action'])
            except HTTPException as e:
                # Si Werkzeug no encuentra la ruta, devolver JSON en lugar de HTML
                return self.json_response({"error": f"Error de enrutamiento: {e.description}"}, e.code)

        # ==========================================
        # 3. ENRUTAMIENTO DEL FRONTEND (REACT COMPILADO)
        # ==========================================
        return self.serve_react_frontend(request.path)

    def serve_react_frontend(self, path):
        clean_path = path.lstrip('/')
        if not clean_path:
            clean_path = 'index.html'

        file_path = os.path.join(self.static_folder, clean_path)

        if os.path.exists(file_path) and os.path.isfile(file_path):
            content_type, _ = mimetypes.guess_type(file_path)
            with open(file_path, 'rb') as f:
                return Response(f.read(), mimetype=content_type or 'application/octet-stream')

        index_path = os.path.join(self.static_folder, 'index.html')
        if os.path.exists(index_path):
            with open(index_path, 'rb') as f:
                return Response(f.read(), mimetype='text/html')
        else:
            return Response(
                "IntegraOne: El frontend no ha sido compilado. Entra a la carpeta 'frontend' y ejecuta 'npm run build'.",
                status=404
            )

    def handle_dataset(self, request, action):
        if not request.is_json:
            return self.json_response({"error": "La petición debe ser JSON"}, 400)

        data = request.json
        model_name = data.get('model')
        payload = data.get('payload', {})

        if not model_name:
            return self.json_response({"error": "Parámetro 'model' es requerido"}, 400)

        # === 1. RUTAS PÚBLICAS (Login) ===
        if model_name == 'base.user' and action == 'login':
            login_str = payload.get('login')
            password_str = payload.get('password')
            user_model = self.registry.get('base.user')
            users = user_model.search(user_id=1, domain=[('login', '=', login_str)])

            if not users or not user_model.check_password(password_str, users[0]['password_hash']):
                return self.json_response({"error": "Credenciales inválidas"}, 401)

            token = self.registry.get('base.session').create_session(users[0]['id'])
            return self.json_response({
                "status": "success",
                "session_token": token,
                "user_data": {"id": users[0]['id'], "name": users[0]['name']}
            })

        # === 2. RUTAS PRIVADAS ===
        session_token = request.headers.get('X-Session-Id')
        if not session_token:
            return self.json_response({"error": "Falta token de sesión"}, 401)

        active_sessions = self.registry.get('base.session').search(user_id=1, domain=[('session_token', '=', session_token), ('is_valid', '=', True)])
        if not active_sessions:
            return self.json_response({"error": "Sesión inválida"}, 401)

        current_user_id = active_sessions[0]['user_id']

        # === 3. EJECUCIÓN ORM ===
        try:
            model_instance = self.registry.get(model_name)
            if action == 'search':
                records = model_instance.search(current_user_id, domain=payload.get('domain', []), fields_to_read=payload.get('fields', []))
                return self.json_response({"status": "success", "data": records})
            # (Aquí irán create, write, unlink en el futuro)
            return self.json_response({"error": f"Acción '{action}' no soportada"}, 400)
        except KeyError as ke:
            return self.json_response({"error": str(ke)}, 404)
        except Exception as e:
            return self.json_response({"error": f"Error interno en el ORM: {str(e)}"}, 500)

    def json_response(self, data, status=200):
        # Añadimos los headers CORS a todas las respuestas exitosas también
        return Response(
            json.dumps(data),
            mimetype='application/json',
            status=status,
            headers={
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type, X-Session-Id',
                'Access-Control-Allow-Methods': 'POST, GET, OPTIONS'
            }
        )

    def __call__(self, environ, start_response):
        return self.wsgi_app(environ, start_response)

    def wsgi_app(self, environ, start_response):
        request = Request(environ)
        response = self.dispatch_request(request)
        return response(environ, start_response)