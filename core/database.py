# core/database.py
import os
import psycopg
from psycopg import sql
from psycopg.rows import dict_row


class DatabaseManager:

    def _create_database_if_missing(self, db_host, db_port, db_user, db_password, db_name):
        """
        Se conecta a la base de datos del sistema ('postgres') para verificar
        si la base de datos destino existe y, si no, la crea físicamente.
        """
        try:
            # Conexión temporal a la BD del sistema 'postgres'
            # Es obligatorio usar autocommit=True porque CREATE DATABASE no admite transacciones
            conn_sys = psycopg.connect(
                host=db_host,
                port=db_port,
                dbname='postgres',
                user=db_user,
                password=db_password,
                autocommit=True
            )

            with conn_sys.cursor() as cur:
                # Verificar en el catálogo del sistema si ya existe la BD
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", [db_name])
                exists = cur.fetchone()

                if not exists:
                    print(f"\n[*] [Database-Init] La base de datos '{db_name}' no existe.")
                    print(f"[*] [Database-Init] Creando '{db_name}' automáticamente en PostgreSQL...")

                    # Usamos psycopg.sql.Identifier por seguridad para evitar inyección SQL en nombres de BD
                    query = sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name))
                    cur.execute(query)

                    print(f"[*] [Database-Init] Base de datos '{db_name}' creada con éxito.\n")

            conn_sys.close()
        except Exception as sys_error:
            print(f"\n[Error Crítico] Falló el intento de creación automática de la BD: {sys_error}")
            raise sys_error

    def get_connection(self):
        """
        Establece y retorna una conexión activa a PostgreSQL.
        Si la base de datos especificada no existe, orquesta su creación automática.
        """
        db_host = os.getenv('DB_HOST', 'localhost')
        db_port = os.getenv('DB_PORT', '5432')
        db_name = os.getenv('DB_NAME', 'integraone_db')
        db_user = os.getenv('DB_USER', 'postgres')
        db_password = os.getenv('DB_PASSWORD', '')

        try:
            # Intento de conexión estándar
            conn = psycopg.connect(
                host=db_host,
                port=db_port,
                dbname=db_name,
                user=db_user,
                password=db_password,
                autocommit=False  # Control estricto de transacciones de negocio
            )
            conn.row_factory = dict_row
            return conn

        except psycopg.OperationalError as e:
            # Capturar el error específico de base de datos inexistente
            if "does not exist" in str(e) or "no existe" in str(e):

                # Ejecutar la rutina de creación automática
                self._create_database_if_missing(db_host, db_port, db_user, db_password, db_name)

                # Reintentar la conexión original ahora que la BD física existe
                try:
                    conn = psycopg.connect(
                        host=db_host,
                        port=db_port,
                        dbname=db_name,
                        user=db_user,
                        password=db_password,
                        autocommit=False
                    )
                    conn.row_factory = dict_row
                    return conn
                except psycopg.OperationalError as retry_error:
                    print(f"[Error] Falló el reintento de conexión a la nueva BD: {retry_error}")
                    raise retry_error
            else:
                # Si el error es por otra razón (ej: contraseña incorrecta o puerto cerrado)
                print(f"\n[Error Crítico] No se pudo conectar a PostgreSQL en {db_host}:{db_port}")
                print(f"Detalle del error: {e}\n")
                raise e


# Instancia global del manejador
db_manager = DatabaseManager()