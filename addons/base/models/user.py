import bcrypt
from core.orm.models import BaseModelORM
from core.orm.fields import CharField, BooleanField, OneToMany
from core.database import db_manager


class User(BaseModelORM):
    _name = 'base.user'
    _table = 'base_user'

    name = CharField(string="Full Name", required=True)
    login = CharField(string="Email / Username", required=True)
    password_hash = CharField(string="Password Hash", required=True)
    active = BooleanField(string="Active Status")

    session_ids = OneToMany('base.session', inverse_name='user_id', string="User Sessions")

    def _auto_init(self):
        """
        Sobrescribe el método de auto-inicialización para inyectar
        el usuario Administrador si la tabla acaba de nacer.
        """
        # 1. Llama al auto-init original para crear la tabla física
        super()._auto_init()

        # 2. Revisa si la tabla está vacía para sembrar (seed) el admin
        conn = db_manager.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(f"SELECT COUNT(*) as total FROM {self._table};")
                total = cur.fetchone()['total']

                if total == 0:
                    print(f"[*] [Bootstrap] Creando usuario Administrador por defecto...")
                    hashed_pwd = self.hash_password('admin123')
                    cur.execute(
                        f"INSERT INTO {self._table} (name, login, password_hash, active) VALUES (%s, %s, %s, %s)",
                        ('Administrador', 'admin', hashed_pwd, True)
                    )
                    conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"[Error] Falló la creación del admin: {e}")
        finally:
            conn.close()

    def hash_password(self, password):
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    def check_password(self, password, hashed_password):
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception:
            return False