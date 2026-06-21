# addons/base/models/session.py
import uuid
from core.orm.models import BaseModelORM
from core.orm.fields import CharField, BooleanField, ManyToOne
from core.database import db_manager

class Session(BaseModelORM):
    _name = 'base.session'
    _table = 'base_session'

    session_token = CharField(string="Session Token Identifier", required=True)
    user_id = ManyToOne('base.user', string="Associated User", required=True)
    is_valid = BooleanField(string="Is Session Active")
    last_activity = CharField(string="Last Activity Timestamp")

    def create_session(self, user_id):
        """
        Genera un token seguro alfanumérico aleatorio (UUIDv4) e inserta
        el registro en PostgreSQL usando los métodos genéricos del ORM.
        """
        token = str(uuid.uuid4())
        values = {
            'session_token': token,
            'user_id': user_id,
            'is_valid': True
        }
        # Se ejecuta bajo el contexto del superusuario (ID 1) para inicializar
        new_id = self.create(user_id=1, values=values)
        if new_id:
            return token
        return None

    def invalidate_token(self, token):
        """
        Inactiva lógicamente una sesión (Logout inmediato).
        """
        # Buscar el ID físico del registro correspondiente al token alfanumérico
        records = self.search(user_id=1, domain=[('session_token', '=', token)])
        if records:
            record_id = records[0]['id']
            return self.write(user_id=1, record_id=record_id, values={'is_valid': False})
        return False