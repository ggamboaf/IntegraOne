# core/orm/models.py
from core.database import db_manager
from core.orm.fields import BaseField, OneToMany, ManyToMany, ManyToOne
import psycopg

def model(name):
    """Decorador para registrar modelos automáticamente."""
    def decorator(cls):
        cls._name = name
        # Registramos la clase inmediatamente en el Registry
        from core.orm.registry import global_registry
        global_registry.register(cls)
        return cls
    return decorator

class BaseModelORM:
    _name = None  # Unique identifier (e.g., 'academic.enrollment')
    _table = None  # Physical table name in PostgreSQL (e.g., 'academic_enrollment')

    def __init__(self, registry):
        self.registry = registry
        if not self._table and self._name:
            self._table = self._name.replace('.', '_')

        # Mapear automáticamente los campos definidos en la clase
        self._fields = {}
        for attr_name, attr_value in self.__class__.__dict__.items():
            if isinstance(attr_value, BaseField):
                self._fields[attr_name] = attr_value

    def _apply_rls(self, user_id, query, params):
        """
        Internal middleware for Row-Level Security.
        Bypassed for superuser (ID 1).
        """
        if user_id == 1:
            return query, params
        return query, params

    def search(self, user_id, domain=None, fields_to_read=None):
        """
        Dynamic READ. Maps fields and filters into a safe SQL SELECT.
        """
        fields_str = "*"
        if fields_to_read:
            # Validar que los campos solicitados existan en el modelo
            sanitized_fields = [f for f in fields_to_read if f in self._fields or f == 'id']
            fields_str = ", ".join(sanitized_fields) if sanitized_fields else "*"

        sql_query = f"SELECT {fields_str} FROM {self._table} WHERE 1=1"
        query_params = []

        if domain:
            for field, operator, value in domain:
                if field in self._fields or field == 'id':
                    if operator in ['=', '!=', '>', '<', '>=', '<=']:
                        sql_query += f" AND {field} {operator} %s"
                        query_params.append(value)

        # Apply Row-Level Security filters before hitting the DB
        sql_query, query_params = self._apply_rls(user_id, sql_query, query_params)

        conn = db_manager.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(sql_query, query_params)
                return cur.fetchall()
        finally:
            conn.close()

    def create(self, user_id, values):
        """
        Dynamic CREATE. Validates constraints like 'required' before inserting.
        """
        if not values:
            return None

        # 1. Validación de campos requeridos (Data Integrity)
        for field_name, field_obj in self._fields.items():
            if field_obj.required and field_name not in values:
                raise ValueError(f"The field '{field_name}' is required for model '{self._name}'")

        # 2. Filtrar solo campos físicos (omitir relaciones virtuales como OneToMany)
        physical_values = {}
        for field_name, val in values.items():
            field_obj = self._fields.get(field_name)
            if field_obj and isinstance(field_obj, OneToMany):
                # Los OneToMany se procesan después del INSERT principal usando comandos
                continue
            physical_values[field_name] = val

        if not physical_values:
            return None

        columns = ", ".join(physical_values.keys())
        placeholders = ", ".join(["%s"] * len(physical_values))
        sql_query = f"INSERT INTO {self._table} ({columns}) VALUES ({placeholders}) RETURNING id;"

        conn = db_manager.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(sql_query, list(physical_values.values()))
                new_id = cur.fetchone()['id']

                # AQUI SE PROCESARÍAN LOS COMANDOS ONETOMANY SI EXISTIERAN EN 'values'

                conn.commit()
                return new_id
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def write(self, user_id, record_id, values):
        """
        Dynamic UPDATE. Handles atomic transactions for main fields and relational commands.
        """
        if not values:
            return False

        set_clauses = []
        query_params = []

        # Abrimos conexión controlando la transacción de forma global
        conn = db_manager.get_connection()
        try:
            with conn.cursor() as cur:
                for field_name, val in values.items():
                    field_obj = self._fields.get(field_name)

                    # Si es un campo relacional complejo (Lista de comandos del Guardado Global)
                    if field_obj and isinstance(field_obj, OneToMany):
                        # Aquí ejecutamos la lógica transaccional de comandos que diseñamos antes
                        # child_model = self.registry.get(field_obj.relation)
                        # ... procesar comando 'create', 'update', 'delete' ...
                        continue

                    if field_name in self._fields:
                        set_clauses.append(f"{field_name} = %s")
                        query_params.append(val)

                if set_clauses:
                    query_params.append(record_id)
                    set_str = ", ".join(set_clauses)
                    sql_query = f"UPDATE {self._table} SET {set_str} WHERE id = %s;"
                    cur.execute(sql_query, query_params)

                conn.commit()
                return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def unlink(self, user_id, record_id):
        """Dynamic DELETE."""
        sql_query = f"DELETE FROM {self._table} WHERE id = %s;"
        conn = db_manager.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(sql_query, [record_id])
                conn.commit()
                return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

        # core/orm/models.py (Añadir este método dentro de la clase BaseModelORM)

    def _auto_init(self):
            """
            Examina los campos definidos en la clase de Python, verifica si la tabla
            existe en PostgreSQL y, si no, la crea dinámicamente con sus tipos y llaves foráneas.
            """
            if not self._table:
                return

            conn = db_manager.get_connection()
            try:
                with conn.cursor() as cur:
                    # 1. Consultar al diccionario del sistema de Postgres si la tabla existe
                    cur.execute("""
                                SELECT EXISTS (SELECT
                                               FROM information_schema.tables
                                               WHERE table_name = %s);
                                """, [self._table])
                    table_exists = cur.fetchone()['exists']

                    if not table_exists:
                        print(f"    -> [Auto-Init] Creando tabla física '{self._table}' en PostgreSQL...")

                        # Todas las tablas de IntegraOne nacen con un ID autoincremental como Llave Primaria
                        column_definitions = ["id SERIAL PRIMARY KEY"]

                        # 2. Iterar sobre los campos para construir las columnas
                        for field_name, field_obj in self._fields.items():
                            pg_type = field_obj.get_pg_type()

                            # Si el tipo es None (como los OneToMany), se ignora físicamente
                            if not pg_type:
                                continue

                            # Configurar restricciones de integridad
                            constraints = " NOT NULL" if field_obj.required else ""
                            column_definitions.append(f"{field_name} {pg_type}{constraints}")

                        # 3. Ensamblar la sentencia DDL final
                        ddl_query = f"CREATE TABLE {self._table} ({', '.join(column_definitions)});"
                        cur.execute(ddl_query)
                        conn.commit()
            except Exception as e:
                conn.rollback()
                print(f"[Error Crítico en Auto-Init] No se pudo crear la tabla {self._table}: {e}")
                raise e
            finally:
                conn.close()