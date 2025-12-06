"""Consulta rápida para mostrar registros en `alumnos` y `courses`.
Usa la misma configuración de `models.engine` (usa DATABASE_URL si está definida).
"""
from models import engine
from sqlalchemy import text

def rows_to_list(res):
    try:
        return [tuple(row) for row in res]
    except Exception:
        return []

if __name__ == '__main__':
    print('Engine URL:', getattr(engine, 'url', None))
    with engine.connect() as conn:
        print('\n-- ALUMNOS --')
        try:
            res = conn.execute(text('SELECT id, matricula, nombre, apellido FROM alumnos'))
            for row in res:
                print(row)
        except Exception as e:
            print('Error reading alumnos:', e)
        print('\n-- COURSES --')
        try:
            res = conn.execute(text('SELECT * FROM courses'))
            cols = res.keys() if hasattr(res, 'keys') else None
            if cols:
                print('Columns:', cols)
            for row in res:
                print(row)
        except Exception as e:
            print('Error reading courses:', e)
