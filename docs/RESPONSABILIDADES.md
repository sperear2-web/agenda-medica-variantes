# Distribución de responsabilidades

Equipo de 5 integrantes. Cada integrante trabaja en **sus propias ramas `feature/*`**, hace
**sus propios commits desde su cuenta de GitHub** (Conventional Commits) y abre **al menos un
Pull Request propio hacia `develop`**, que debe ser revisado y aprobado por otro integrante.

> **Regla de autoría.** Ningún integrante hace commits en nombre de otro. El historial de Git y
> la pestaña *Insights → Contributors* de GitHub son evidencia de la rúbrica (trabajo colaborativo).

## Resumen

| # | Integrante | Usuario GitHub | Rol | Ramas feature | Release |
|---|------------|----------------|-----|---------------|---------|
| 1 | Perea Romero Steven José | @sperear2-web | Líder SCM e integración | `feature/estructura-base`, `feature/release-workflow` | v1.0.0 / v1.1.0 |
| 2 | Chafla Guamán Andy Bryan | @por-confirmar | Pacientes, exportación estática y CD | `feature/pacientes`, `feature/exportacion-estatica`, `feature/cd-github-pages` | v1.0.0 / v1.1.0 |
| 3 | Rodríguez Cruz Joan Martin | @por-confirmar | Módulo de citas | `feature/citas` | v1.0.0 |
| 4 | Minda Granja Erick Adrian | @por-confirmar | CI y pruebas automatizadas | `feature/ci-pruebas`, `feature/prueba-fallida` | v1.0.0 |
| 5 | Aveiga Herrera Luis Mario | @por-confirmar | Variabilidad y reportes (Premium) | `feature/variabilidad`, `feature/reportes` | v1.1.0 |

Revisión cruzada de PRs (aprobación obligatoria por otra persona):
1 → revisa 2 · 2 → revisa 3 · 3 → revisa 4 · 4 → revisa 5 · 5 → revisa 1.

## Detalle por integrante

### 1. Perea Romero Steven José — Líder SCM e integración
- **`feature/estructura-base`**: proyecto Django (`manage.py`, `agenda/`), `pyproject.toml`,
  `requirements*.txt`, `.env.example`, `.gitignore`, plantilla base y estilos, `core/features.py`
  y `config/features.json` iniciales, README.
- **`feature/release-workflow`**: `.github/workflows/release.yml`, `CHANGELOG.md`.
- Crear el repositorio, las ramas `main`/`develop`, la protección de ramas, `CONTRIBUTING.md`
  y la plantilla de PR. [ACCIÓN HUMANA]
- Merge `develop → main` y tags **v1.0.0** y **v1.1.0**; verificar los GitHub Releases.
- Coordina el informe técnico (`docs/INFORME.md`).
- Video: presentación y bloque «Repositorio, ramas e historial».

### 2. Chafla Guamán Andy Bryan — Pacientes, exportación estática y despliegue continuo
- **`feature/pacientes`**: app `pacientes` (modelo, formulario, vistas, plantillas, admin) y
  comando `seed_demo`.
- **`feature/exportacion-estatica`**: exportación con django-distill (`URL_PREFIX`, modo demo de
  solo lectura), `scripts/build_site.sh`, portada generada desde `features.json` y verificador
  de enlaces. El CI la usa en su etapa de build.
- **`feature/cd-github-pages`**: job de despliegue a GitHub Pages condicionado a las pruebas y
  smoke test post-despliegue. Activar GitHub Pages. [ACCIÓN HUMANA]
- Video: bloque «Despliegue automatizado».

### 3. Rodríguez Cruz Joan Martin — Módulo de citas
- **`feature/citas`**: app `citas` (modelos `Especialista` y `Cita`, regla de fecha pasada,
  detección de choque de horario en `citas/services.py`, agendar/cancelar/listar/detalle, admin)
  y panel de inicio (`core/views.py`).
- Redacta en el informe la «Descripción del sistema».
- Video: parte del bloque «Variantes y reutilización» (demostración en local).

### 4. Minda Granja Erick Adrian — Integración continua y pruebas
- **`feature/ci-pruebas`**: suite pytest (40+ casos) y `.github/workflows/ci.yml`
  (lint, check, pruebas por variante con JUnit y cobertura, build, artefactos, resumen).
- **`feature/prueba-fallida`**: introduce el bug en la detección de choques, evidencia la
  ejecución roja y luego el commit `fix:` que deja el pipeline en verde.
- Diagrama CI/CD (`docs/diagrama-cicd.*`).
- Video: bloques «Integración continua» y «Prueba fallida y corrección».

### 5. Aveiga Herrera Luis Mario — Variabilidad y variante Premium
- **`feature/variabilidad`**: esquema y validador de `features.json`, comando
  `validate_features`, decorador `@feature_required`, template tag `{% if_feature %}`,
  inclusión condicional de URLs, múltiples especialistas.
- **`feature/reportes`**: app `reportes` (estadísticas y exportación CSV).
- Modelo de características (`docs/modelo-caracteristicas.md` y `.drawio`).
- Video: bloque «Variantes y reutilización» y conclusiones.

## Plan de releases

| Versión | Contenido | Ramas integradas |
|---------|-----------|------------------|
| **v1.0.0** | Núcleo + variante Básica + CI funcionando | estructura-base, pacientes, citas, exportacion-estatica, ci-pruebas, prueba-fallida, release-workflow |
| **v1.1.0** | Variante Premium + CD a GitHub Pages + validación de configuraciones | variabilidad, reportes, cd-github-pages |

## Compromiso mínimo por integrante (rúbrica)

- [ ] Al menos 1 rama `feature/*` propia
- [ ] Al menos 3 commits propios con Conventional Commits
- [ ] Al menos 1 Pull Request propio hacia `develop`, aprobado por otro integrante
- [ ] Al menos 1 revisión/aprobación de PR de otro integrante
- [ ] Participación hablada y con pantalla compartida en el video
