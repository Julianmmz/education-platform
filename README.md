# EduPlatform

Plataforma web para gestionar cursos, comisiones, clases en vivo y el progreso de estudiantes de un bootcamp/academia. Hecha con Flask + SQLAlchemy, pensada como demo/base para un LMS simple.

## Roles

La app tiene cuatro roles con vistas y permisos distintos:

| Rol | Qué puede hacer |
|---|---|
| **Estudiante** | Ver sus cursos inscriptos, materiales (PDF/video/links), progreso, clases grabadas, asistencia. |
| **Docente** | Ver comisiones a cargo, dashboard de progreso de alumnos, tomar asistencia. |
| **Asistente** | Cargar clases (resumen, próximos pasos, asistencia) para las comisiones. |
| **Admin** | ABM de usuarios, docentes, cursos, comisiones, módulos/contenido y clases. |

## Stack

- Python 3 + Flask 3
- Flask-SQLAlchemy (SQLite por defecto)
- Flask-Login para autenticación
- Server-side rendering con Jinja2 + Web Components livianos (sin build step de frontend)

## Puesta en marcha

```bash
git clone https://github.com/Julianmmz/education-platform.git
cd education-platform

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

python seed.py                  # crea eduplatform.db con datos de demo
python run.py                   # http://127.0.0.1:5000
```

`config.py` lee `DATABASE_URL` y `SECRET_KEY` de variables de entorno si querés apuntar a otra base o cambiar la clave (si no, usa valores por defecto de desarrollo).

## Usuarios de prueba

Generados por `seed.py`:

| Rol | Email | Contraseña |
|---|---|---|
| Admin | admin@eduplatform.com | admin1234 |
| Asistente | asistente@eduplatform.com | assist1234 |
| Docente | esteban@eduplatform.com | teacher1234 |
| Estudiante | estudiante@eduplatform.com | demo1234 |
| Estudiante | mgarcia@gmail.com | demo1234 |
| Estudiante | lperez@gmail.com | demo1234 |

## Estructura del proyecto

```
app/
  models.py            # modelos SQLAlchemy (ver docs/ARCHITECTURE.md)
  routes/              # un blueprint por área (auth, courses, admin, teacher_panel, assistant, ...)
  templates/            # vistas Jinja2, organizadas por área
  static/               # CSS y JS (web components)
run.py                  # entrypoint de desarrollo
seed.py                 # carga datos de demo (borra y recrea la base)
config.py               # configuración (DB URI, secret key)
```

Más detalle del modelo de datos y las rutas en [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Notas

Este repo es una demo/base de desarrollo: usa el servidor embebido de Flask (`debug=True`) y SQLite. No está pensado para producción tal cual está.
