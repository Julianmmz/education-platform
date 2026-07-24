# Arquitectura

## Modelo de datos

```
User (student|teacher|assistant|admin)
 └─ Enrollment ──> Commission ──> Course
                     │              └─ Module ──> Section ──> ContentItem
                     │                                            └─ ContentProgress (por Enrollment)
                     ├─ Teacher
                     └─ ClassSession ──> Attendance (por User)
```

- **Course**: un curso/producto (ej. "Full Stack AI Solutions"). Tiene `course_type` (Bootcamp, Curso, Carrera, Simulador, e-learning) y una jerarquía de contenido `Module → Section → ContentItem`.
- **Commission**: una cohorte/dictado concreto de un curso (fechas, horario, docente, link de Discord/repo). Un curso puede tener varias comisiones a lo largo del tiempo.
- **Enrollment**: inscripción de un `User` (student) a una `Commission`. Tiene `status` (inscripto, pendiente, terminado, aprobado) y es el punto de entrada para ver progreso y clases.
- **ContentProgress**: marca de lectura/rating de un estudiante sobre un `ContentItem` puntual, asociada a su `Enrollment`.
- **ClassSession**: una clase en vivo grabada de una comisión, con resumen (`ai_summary`), próximos pasos y duración.
- **Attendance**: asistencia (P/A/L) de cada estudiante a una `ClassSession`.

Los modelos están en [app/models.py](../app/models.py).

## Rutas (blueprints)

Cada área de la app es un blueprint independiente en `app/routes/`:

| Blueprint | Prefijo | Para quién | Contenido |
|---|---|---|---|
| `auth` | `/` | todos | login/logout |
| `courses` | `/` | student | dashboard de cursos inscriptos, detalle de curso |
| `materials` | — | student | materiales de un módulo/sección |
| `classes` | — | student | clases grabadas y asistencia |
| `profile` | — | student | perfil, créditos, beneficios, contacto |
| `repo` | — | student | vista del repo de la comisión |
| `admin` | `/admin` | admin | ABM de usuarios, docentes, cursos, comisiones, módulos, clases |
| `teacher_panel` | — | teacher | dashboard de progreso y asistencia de sus comisiones |
| `assistant` | — | assistant | carga de clases (resumen, próximos pasos, asistencia) |

El control de acceso por rol se resuelve con el decorador `role_required` en [app/utils.py](../app/utils.py), combinado con `@login_required` de Flask-Login.

## Frontend

No hay build step: los templates son Jinja2 server-rendered (`app/templates/`) y el JS es Web Components vanilla (`app/static/js/components/`), sin framework ni bundler.

## Datos de demo

`seed.py` borra y recrea la base (`db.drop_all()` + `db.create_all()`) y carga un curso de ejemplo con 5 módulos, 3 estudiantes, 17 clases grabadas y asistencia simulada. Correrlo es destructivo sobre cualquier dato existente en `eduplatform.db` — pensado solo para entornos de desarrollo/demo.
