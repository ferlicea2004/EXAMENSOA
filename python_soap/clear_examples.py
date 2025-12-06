from sqlalchemy import create_engine, text
import os

url = os.environ.get('DATABASE_URL')
if not url:
    print('DATABASE_URL not set')
    raise SystemExit(1)
print('Using DATABASE_URL=', url)
engine = create_engine(url)
with engine.begin() as conn:
    try:
        tables = [r[0] for r in conn.execute(text('SHOW TABLES')).fetchall()]
    except Exception as e:
        print('Error listing tables:', e)
        raise
    print('Tables found:', tables)
    # delete alumnos
    if 'alumnos' in tables:
        try:
            conn.execute(text('DELETE FROM alumnos'))
            print('Deleted all rows from alumnos')
        except Exception as e:
            print('Error deleting alumnos:', e)
    else:
        print('No alumnos table found')
    # find course table
    course_table = None
    for t in tables:
        if t.lower().startswith('course') or t.lower().startswith('courses'):
            course_table = t
            break
    if course_table:
        try:
            conn.execute(text(f'DELETE FROM `{course_table}`'))
            print(f'Deleted all rows from {course_table}')
        except Exception as e:
            print('Error deleting courses table', course_table, e)
    else:
        print('No course table found')
    # show counts
    for t in ['alumnos', course_table]:
        if not t:
            continue
        try:
            cnt = conn.execute(text(f'SELECT COUNT(*) FROM `{t}`')).scalar()
            print(f'{t} count =', cnt)
        except Exception:
            pass
print('Done')
