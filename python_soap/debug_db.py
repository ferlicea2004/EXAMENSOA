"""Script de diagnóstico para listar tablas usando la misma configuración de la app.

Uso: ejecutar desde `python_soap` con el entorno y `DATABASE_URL` si quieres probar MySQL.
"""
from models import engine
from sqlalchemy import text

if __name__ == '__main__':
    print('Engine URL:', getattr(engine, 'url', 'unknown'))
    try:
        with engine.connect() as conn:
            try:
                res = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
                tables = [row[0] for row in res]
            except Exception:
                try:
                    res = conn.execute(text('SHOW TABLES'))
                    tables = [row[0] for row in res]
                except Exception as e:
                    print('Error ejecutando consultas:', e)
                    raise
        print('Tablas encontradas:', tables)
    except Exception as e:
        print('Error conectando a la BD:', e)
