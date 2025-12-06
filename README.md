Plataforma Unificada - Examen

Proyecto de ejemplo que implementa una primera fase de integración requerida por el enunciado.

Estructura principal
- `python_soap/`: Servicio SOAP (Python + SQLAlchemy). Expone operaciones para `Alumno`.
- `frontend/`: Mini front-end HTML/JS que consume el servicio SOAP (a través de un proxy JSON) y una API REST externa de `Curso`.

Requisitos
- Python 3.8+

Ejecución rápida (desarrollo)
1) Servicio Python (SOAP + proxy + static frontend)

```powershell
cd c:\Users\filib\Documents\ExamenSOA\python_soap
python -m venv .venv; .\.venv\Scripts\Activate
pip install -r requirements.txt
python app.py
```

- El servicio escucha por defecto en `http://127.0.0.1:5000`.
 - El servicio escucha por defecto en `http://127.0.0.1:5000`.
 - Configuración de base de datos (prioridad):
 - Usa `DATABASE_URL` si quieres conectar a tu MySQL (Railway). Si no está definida, usa `sqlite:///alumnos.db`.

2) Frontend
- Abre `c:\Users\filib\Documents\ExamenSOA\frontend\index.html` o visita `http://127.0.0.1:5000/` si corres `app.py` que sirve los archivos estáticos.

Notas
- La parte REST (Java) no está incluida en detalle aquí; el frontend intenta consumir `http://localhost:8080/api/courses` para los cursos. Puedes exponer tu servicio Java en esa URL o modificar el frontend.
- No incluyo la contraseña de Railway en los archivos. Pasa la cadena `DATABASE_URL` como variable de entorno o configura en Railway antes de desplegar.
