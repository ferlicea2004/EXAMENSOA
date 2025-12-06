from flask import Flask, request, jsonify, send_from_directory, Response
from models import SessionLocal, init_db, Alumno
import xml.etree.ElementTree as ET
import os
from sqlalchemy import text
from models import engine

app = Flask(__name__, static_folder='../frontend', static_url_path='/')

init_db()

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/soap', methods=['POST'])
def soap_endpoint():
    # Expect raw XML SOAP envelope in the body
    try:
        xml = request.data.decode('utf-8')
        root = ET.fromstring(xml)
        # naive parse: find Body and first child
        body = None
        for child in root:
            if child.tag.lower().endswith('body'):
                body = child
                break
        if body is None:
            return make_soap_fault('Missing Body')
        # Operation is the first element inside Body
        op = None
        for elem in body:
            op = elem
            break
        if op is None:
            return make_soap_fault('No operation found')
        op_name = strip_ns(op.tag)
        if op_name.lower() == 'registeralumno':
            matricula = get_text(op, 'matricula')
            nombre = get_text(op, 'nombre')
            apellido = get_text(op, 'apellido')
            result = register_alumno(matricula, nombre, apellido)
            return make_soap_response('RegisterAlumnoResponse', result)
        elif op_name.lower() == 'deletealumno':
            matricula = get_text(op, 'matricula')
            result = delete_alumno(matricula)
            return make_soap_response('DeleteAlumnoResponse', result)
        else:
            return make_soap_fault(f'Unknown operation: {op_name}')
    except ET.ParseError:
        return make_soap_fault('XML parse error')
    except Exception as e:
        return make_soap_fault(str(e))

@app.route('/soap_proxy', methods=['POST'])
def soap_proxy():
    # Proxy for frontend: accept JSON {action: register|delete, matricula, nombre, apellido}
    payload = request.get_json()
    if not payload or 'action' not in payload:
        return jsonify({'error': 'invalid payload'}), 400
    action = payload['action']
    if action == 'register':
        matricula = payload.get('matricula')
        nombre = payload.get('nombre')
        apellido = payload.get('apellido')
        ok, msg = register_alumno(matricula, nombre, apellido)
        status = 200 if ok else 400
        return jsonify({'ok': ok, 'message': msg}), status
    elif action == 'delete':
        matricula = payload.get('matricula')
        ok, msg = delete_alumno(matricula)
        status = 200 if ok else 404
        return jsonify({'ok': ok, 'message': msg}), status
    else:
        return jsonify({'error': 'unknown action'}), 400


@app.route('/debug/tables', methods=['GET'])
def debug_tables():
    """Endpoint de diagnóstico: lista tablas visibles por la conexión configurada.
    Devuelve JSON con driver y listado de tablas, o mensaje de error."""
    try:
        # Detect driver
        driver = None
        try:
            driver = engine.url.get_driver_name() if hasattr(engine.url, 'get_driver_name') else engine.dialect.name
        except Exception:
            try:
                driver = engine.dialect.name
            except Exception:
                driver = 'unknown'

        with engine.connect() as conn:
            if 'mysql' in driver:
                res = conn.execute(text('SHOW TABLES'))
                tables = [row[0] for row in res]
            else:
                # Assume SQLite or others: query sqlite_master
                try:
                    res = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
                    tables = [row[0] for row in res]
                except Exception:
                    # Fallback generic
                    res = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = database()"))
                    tables = [row[0] for row in res]

        return jsonify({'driver': driver, 'tables': tables})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/alumnos', methods=['GET'])
def list_alumnos():
    """Retorna la lista de alumnos en formato JSON."""
    db = SessionLocal()
    try:
        rows = db.query(Alumno).all()
        out = []
        for a in rows:
            out.append({'id': a.id, 'matricula': a.matricula, 'nombre': a.nombre, 'apellido': a.apellido})
        return jsonify(out)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

# Helper DB operations

def register_alumno(matricula, nombre, apellido):
    if not matricula or not nombre:
        return False, 'matricula and nombre required'
    db = SessionLocal()
    try:
        existing = db.query(Alumno).filter(Alumno.matricula == matricula).first()
        if existing:
            return False, 'matricula already exists'
        a = Alumno(matricula=matricula, nombre=nombre, apellido=apellido)
        db.add(a)
        db.commit()
        return True, 'alumno registrado'
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        db.close()

def delete_alumno(matricula):
    if not matricula:
        return False, 'matricula required'
    db = SessionLocal()
    try:
        a = db.query(Alumno).filter(Alumno.matricula == matricula).first()
        if not a:
            return False, 'alumno not found'
        db.delete(a)
        db.commit()
        return True, 'alumno eliminado'
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        db.close()

# Simple SOAP helpers

def make_soap_response(action, message):
    envelope = f'''<?xml version="1.0"?>
    <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
      <soap:Body>
        <{action}>
          <message>{escape_xml(message)}</message>
        </{action}>
      </soap:Body>
    </soap:Envelope>'''
    return Response(envelope, mimetype='text/xml')

def make_soap_fault(reason):
    envelope = f'''<?xml version="1.0"?>
    <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
      <soap:Body>
        <soap:Fault>
          <faultcode>soap:Server</faultcode>
          <faultstring>{escape_xml(reason)}</faultstring>
        </soap:Fault>
      </soap:Body>
    </soap:Envelope>'''
    return Response(envelope, status=500, mimetype='text/xml')

# small XML helpers

def strip_ns(tag):
    if '}' in tag:
        return tag.split('}', 1)[1]
    return tag

def get_text(elem, name):
    for child in elem:
        if strip_ns(child.tag).lower() == name.lower():
            return child.text or ''
    return ''

def escape_xml(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            .replace('"', '&quot;').replace("'", '&apos;'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5000'))
    app.run(host='0.0.0.0', port=port)
