# core/orm/registry.py
import os
import importlib
import inspect
from core.orm.models import BaseModelORM


class Registry:
    def __init__(self):
        # Diccionario centralizador: {'academic.enrollment': InstanciaDeModelo}
        self._models = {}

    def get(self, model_name):
        """
        Retorna la instancia única de un modelo a partir de su _name.
        """
        if model_name not in self._models:
            raise KeyError(f"El modelo '{model_name}' no está registrado en IntegraOne.")
        return self._models[model_name]

    def load_models(self, addons_path='addons'):
        """
        Escanea de forma recursiva la carpeta de addons, importa los módulos de Python
        e inspecciona e instancia las clases que heredan de BaseModelORM.
        """
        if not os.path.exists(addons_path):
            print(f"[Advertencia] El directorio de addons '{addons_path}' no existe.")
            return self

        print("[*] Inicializando Registry: Escaneando módulos e inyectando modelos...")

        # Recorrer la estructura de carpetas buscando directorios llamados 'models'
        for root, dirs, files in os.walk(addons_path):
            if 'models' in dirs:
                models_dir = os.path.join(root, 'models')

                # Convertir la ruta del sistema de archivos a notación de módulo de Python
                # Ejemplo: addons/base/models -> addons.base.models
                module_prefix = models_dir.replace(os.sep, '.')

                for file in os.listdir(models_dir):
                    if file.endswith('.py') and file != '__init__.py':
                        # Construir el nombre completo del módulo (ej: addons.base.models.user)
                        module_name = f"{module_prefix}.{file[:-3]}"
                        try:
                            # Importar el script dinámicamente en la memoria de Python
                            mod = importlib.import_module(module_name)

                            # Buscar clases dentro del archivo importado
                            for name, obj in inspect.getmembers(mod, inspect.isclass):
                                # Validar que herede de BaseModelORM y no sea la clase abstracta original
                                if issubclass(obj, BaseModelORM) and obj != BaseModelORM:
                                    if hasattr(obj, '_name') and obj._name:
                                        # Instanciar el modelo pasando este registry al constructor
                                        model_instance = obj(self)
                                        self._models[obj._name] = model_instance
                                        print(f"    -> [Registrado] {obj._name} con clase '{obj.__name__}'")
                        except Exception as e:
                            print(f"[Error] Falló la carga del módulo {module_name}: {e}")

        self._setup_relations()
        return self

    def _setup_relations(self):
        """
        Fase de post-carga. Ejecuta el motor de inicialización de base de datos
        para cada modelo registrado en el framework, respetando la jerarquía de dependencias.
        """
        print("[*] Iniciando sincronización de esquemas con la Base de Datos...")

        # 1. ORDEN DE PRIORIDAD ABSOLUTA (Bootstrap)
        # base.user no depende de nadie, debe crearse primero.
        # base.session depende de base.user, va en segundo lugar.
        ordered_models = ['base.user', 'base.session']

        # 2. Agregar dinámicamente el resto de modelos de negocio (módulos extra)
        for model_name in self._models.keys():
            if model_name not in ordered_models:
                ordered_models.append(model_name)

        # 3. Ejecutar el Auto-Init en el orden estructural seguro
        for model_name in ordered_models:
            if model_name in self._models:
                model_instance = self._models[model_name]
                model_instance._auto_init()

        print("[*] Sincronización de base de datos completada con éxito.")

global_registry = Registry()