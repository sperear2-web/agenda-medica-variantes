# Agenda Médica — línea de productos con variantes Básica y Premium

Sistema sencillo de **agendamiento de citas médicas** desarrollado para el *Componente Práctico 2*
de **Gestión de la Configuración de Software** (UNEMI). El foco del proyecto no es la complejidad
funcional, sino la aplicación de procesos y herramientas de SCM: control de versiones, integración
continua, despliegue continuo y **gestión de la variabilidad** con una única base de código.

## Módulos

| App Django   | Responsabilidad |
|--------------|-----------------|
| `core`       | Panel de inicio, plantilla base, gestión de características (`core/features.py`), context processor y comando `seed_demo`. |
| `pacientes`  | Registro, listado y detalle de pacientes. |
| `citas`      | Especialistas y citas: agendar, listar, ver detalle y cancelar. Reglas: no agendar en el pasado, no permitir choque de horario del mismo especialista (citas de 30 min). |
| `reportes`   | Estadísticas de citas y exportación CSV (solo variante Premium). |
| `agenda`     | Proyecto Django: `settings.py`, `urls.py`, `wsgi.py`. |

Autenticación con `django.contrib.auth` (login/logout) y administración con el admin de Django (`/admin/`).

## Stack

- Python 3.12 · Django 5.2 LTS · SQLite (sin servicios externos)
- `django-environ` (configuración por variables de entorno) · `django-distill` (exportación estática)
- `jsonschema` (validación del modelo de características)
- pytest + pytest-django + pytest-cov · ruff
- GitHub · GitHub Actions (CI/CD) · GitHub Pages (demo estática)

## Variantes del producto

| Característica                    | Clave                 | Tipo        | Básica | Premium (Clínica) |
|-----------------------------------|-----------------------|-------------|:------:|:-----------------:|
| Inicio de sesión                  | `login`               | Obligatoria | Sí     | Sí                |
| Gestión de pacientes              | `pacientes`           | Obligatoria | Sí     | Sí                |
| Agendar / cancelar / listar citas | `citas`               | Obligatoria | Sí     | Sí                |
| Múltiples especialistas           | `multi_especialistas` | Opcional    | No     | Sí                |
| Reportes estadísticos             | `reportes`            | Opcional    | No     | Sí                |
| Exportación de reportes (CSV)     | `exportacion`         | Opcional    | No     | Sí                |

Restricción del modelo: **`exportacion` requiere `reportes`**. La fuente única de verdad es
[`config/features.json`](config/features.json).

En la variante **Básica** el consultorio trabaja con un único especialista (el marcado como
*principal*): el formulario de cita no muestra el campo especialista y lo asigna automáticamente;
las rutas `/citas/especialistas/` y `/reportes/` responden **404**.

## Ejecución local

Requisitos: Python 3.12 (o 3.13) y Git.

```bash
git clone https://github.com/sperear2-web/agenda-medica-variantes.git
cd agenda-medica-variantes
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1      Linux/macOS:  source .venv/bin/activate
pip install -r requirements-dev.txt

# Configuración: copie la plantilla y genere una SECRET_KEY
cp .env.example .env            # PowerShell: Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"   # pegue el valor en SECRET_KEY de .env

python manage.py migrate
python manage.py seed_demo      # datos de ejemplo + usuario "demo" (contraseña = DEMO_PASSWORD o aleatoria)
python manage.py runserver
```

Abra <http://127.0.0.1:8000/> e ingrese con el usuario `demo`.

> `SECRET_KEY` y cualquier configuración sensible se leen **solo** de variables de entorno o de
> un `.env` local que nunca se versiona. Si falta `SECRET_KEY`, Django no arranca.

## Cambiar de variante

La variante se selecciona con la variable de entorno `APP_VARIANT` (`basica` | `premium`).
Se recomienda una base SQLite por variante para que los datos de demostración coincidan:

```bash
# Linux/macOS (bash)
APP_VARIANT=premium DATABASE_URL=sqlite:///db-premium.sqlite3 python manage.py migrate
APP_VARIANT=premium DATABASE_URL=sqlite:///db-premium.sqlite3 python manage.py seed_demo
APP_VARIANT=premium DATABASE_URL=sqlite:///db-premium.sqlite3 python manage.py runserver
```

```powershell
# Windows PowerShell
$env:APP_VARIANT = "premium"; $env:DATABASE_URL = "sqlite:///db-premium.sqlite3"
python manage.py migrate; python manage.py seed_demo; python manage.py runserver
```

También puede fijar `APP_VARIANT` y `DATABASE_URL` en el archivo `.env`.

## Exportación estática (demo para GitHub Pages)

La demo publicada se genera con **django-distill** a partir del mismo código. Por cada variante
se crea una base SQLite temporal, se cargan los datos de `seed_demo` y se exportan a HTML las
páginas de lectura (panel, pacientes, citas y, en Premium, especialistas y reportes).

```bash
# Linux/macOS o Git Bash en Windows
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
BASE_PATH=/agenda-medica-variantes bash scripts/build_site.sh          # genera _site/{index.html,basica/,premium/}
python scripts/verificar_sitio.py _site --base /agenda-medica-variantes  # comprueba que no haya enlaces rotos
```

| Variable | Uso |
|----------|-----|
| `STATIC_EXPORT=1` | Lo activa el script: usuario demo en memoria y solo métodos GET/HEAD (`core/middleware.py`). |
| `URL_PREFIX` | Publica todas las rutas bajo un subdirectorio, p. ej. `agenda-medica-variantes/basica`. |
| `BASE_PATH` | Ruta donde se servirá el sitio (`/agenda-medica-variantes` en GitHub Pages de proyecto). |

> La versión publicada es una **demo estática de solo lectura**: el inicio de sesión, el registro
> de pacientes y agendar/cancelar citas se demuestran ejecutando el proyecto en local.

## Pruebas

```bash
pytest                                  # variante del .env (por defecto basica)
APP_VARIANT=premium pytest --cov        # variante premium con cobertura
```

Requieren `SECRET_KEY` en el entorno o en `.env`. Usan SQLite en memoria y no dependen de
servicios externos. Las pruebas que dependen de la variante la fijan explícitamente con la
fixture `usar_variante`, por eso la suite completa debe pasar con cualquier `APP_VARIANT`.

| Archivo | Qué verifica |
|---------|--------------|
| `tests/test_citas.py` | Fecha pasada, choque de horarios, formulario, cancelación, vistas de agendar/cancelar |
| `tests/test_features.py` | `is_feature_enabled()` por variante, obligatorias activas, 404/200 según variante |
| `tests/test_pacientes.py` | Login obligatorio, inicio de sesión, registro de pacientes, cédula única |
| `tests/test_exportacion.py` | Modo de exportación estática (solo lectura) y `URL_PREFIX` |

## Integración continua

Workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml), en cada *push* y *Pull Request*
hacia `develop` y `main`:

```
Lint y verificaciones ──► Pruebas (basica) ──┐
 ruff · check ·           Pruebas (premium) ─┴─► Build sitio estático ──► Resumen
 makemigrations --check    JUnit + cobertura      distill + zip + artefacto
```

| Job (nombre del *check*) | Pasos |
|--------------------------|-------|
| **Lint y verificaciones** | checkout · Python 3.12 con caché de pip · dependencias · `ruff` · `manage.py check` · `makemigrations --check` |
| **Pruebas (basica)** / **Pruebas (premium)** | `pytest` con `APP_VARIANT` de la matriz · JUnit XML · cobertura · artefacto `reportes-pruebas-<variante>` |
| **Build sitio estático** | `scripts/build_site.sh` (collectstatic + django-distill) · verificación de enlaces · `.zip` · artefacto `sitio-estatico` |
| **Resumen** | Tabla de resultados en *Summary* (`$GITHUB_STEP_SUMMARY`) |

Los cuatro primeros jobs son los *status checks* obligatorios de la protección de ramas.
Si una prueba falla, el build no se ejecuta y el PR no puede integrarse. Cómo localizar un
error en los logs: [docs/ESCENARIO_PRUEBA_FALLIDA.md](docs/ESCENARIO_PRUEBA_FALLIDA.md).

## Documentación del proyecto

- [Guía de contribución: ramas, commits, PRs y releases](CONTRIBUTING.md)
- [Historial de cambios](CHANGELOG.md)
- [Distribución de responsabilidades](docs/RESPONSABILIDADES.md)
- [Escenario de prueba fallida y corrección](docs/ESCENARIO_PRUEBA_FALLIDA.md)
