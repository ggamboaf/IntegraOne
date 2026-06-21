# core/orm/fields.py

class BaseField:
    def __init__(self, string="", required=False, compute=None, depends=None, store=False):
        self.string = string
        self.required = required
        self.compute = compute
        self.depends = depends or []
        self.store = store

    def get_pg_type(self):
        raise NotImplementedError("Cada campo debe definir su tipo de PostgreSQL.")

class CharField(BaseField):
    def get_pg_type(self):
        return "VARCHAR(255)"

class IntegerField(BaseField):
    def get_pg_type(self):
        return "INTEGER"

class FloatField(BaseField):
    def get_pg_type(self):
        return "NUMERIC"

class BooleanField(BaseField):
    def get_pg_type(self):
        return "BOOLEAN DEFAULT TRUE"

class ManyToOne(BaseField):
    def __init__(self, relation, string="", **kwargs):
        super().__init__(string=string, **kwargs)
        self.relation = relation

    def get_pg_type(self):
        # Una relación ManyToOne es físicamente un INTEGER que apunta a otra tabla.
        # El formato del nombre de la tabla destino será 'modelo_bloque_tabla'
        target_table = self.relation.replace('.', '_')
        return f"INTEGER REFERENCES {target_table}(id) ON DELETE CASCADE"

class OneToMany(BaseField):
    def __init__(self, relation, inverse_name, string="", **kwargs):
        super().__init__(string=string, **kwargs)
        self.relation = relation
        self.inverse_name = inverse_name

    def get_pg_type(self):
        # Los OneToMany son virtuales, no generan columnas físicas en esta tabla
        return None

class ManyToMany(BaseField):
    def __init__(self, relation, relation_table=None, column_source=None, column_dest=None, string="", **kwargs):
        super().__init__(string=string, **kwargs)
        self.relation = relation
        self.relation_table = relation_table
        self.column_source = column_source
        self.column_dest = column_dest

    def get_pg_type(self):
        # Las relaciones ManyToMany requieren una tabla intermedia, no una columna
        return None