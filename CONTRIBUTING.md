# Guía de contribución

Este documento define el proceso de Gestión de la Configuración del proyecto: ramas, commits,
revisiones, protección de ramas y releases.

## 1. Estrategia de ramas

```
main ──────●───────────────────────●──────────────►   estable; solo recibe merges desde develop
           │ v1.0.0                │ v1.1.0              (cada merge = un release con tag)
develop ───●──●──●──●──●──●──●──●──●──────────────►   integración; recibe PRs de feature/*
              ╰─feature/citas─╯
```

| Rama | Propósito | Se crea desde | Se integra en | ¿Push directo? |
|------|-----------|---------------|---------------|----------------|
| `main` | Código estable y publicado | — | — | **No** (solo PR desde `develop`) |
| `develop` | Integración continua del equipo | `main` | `main` | **No** (solo PR desde `feature/*`) |
| `feature/<nombre>` | Una funcionalidad o tarea | `develop` | `develop` | Sí, por su autor |

Reglas:
- Un nombre de rama por funcionalidad, en minúsculas y con guiones: `feature/reportes`.
- Antes de abrir un PR, actualice su rama con `develop` (`git pull origin develop`) y resuelva conflictos.
- Las ramas `feature/*` se eliminan después de su merge.

## 2. Convención de commits (Conventional Commits 1.0.0)

```
<tipo>(<alcance opcional>): <descripción en imperativo, minúsculas, sin punto final>
```

| Tipo | Uso | Ejemplo |
|------|-----|---------|
| `feat` | Nueva funcionalidad | `feat(citas): agrega cancelación de citas` |
| `fix` | Corrección de error | `fix(citas): corrige detección de choque de horarios` |
| `test` | Pruebas | `test(citas): valida que no se agende en fecha pasada` |
| `ci` | Pipelines CI/CD | `ci: agrega matriz por variante` |
| `docs` | Documentación | `docs: documenta cómo cambiar de variante` |
| `chore` | Mantenimiento, configuración, releases | `chore(release): v1.0.0` |
| `refactor` | Cambio interno sin alterar comportamiento | `refactor(core): extrae servicio de reportes` |

Los cambios incompatibles se marcan con `!` (`feat!: ...`) y elevan la versión MAJOR.

## 3. Flujo de trabajo de un integrante

```bash
git checkout develop
git pull origin develop
git checkout -b feature/<nombre>
# ... cambios ...
git add <archivos>
git commit -m "feat(<alcance>): <descripción>"
git push -u origin feature/<nombre>
# Abrir PR en GitHub: base = develop, compare = feature/<nombre>
```

## 4. Pull Requests y revisión

- Todo cambio entra a `develop` y a `main` **mediante Pull Request**.
- Use la plantilla de PR y complete la lista de verificación.
- Se requiere **al menos 1 aprobación** de otro integrante (rotación en `docs/RESPONSABILIDADES.md`)
  y **el CI en verde**. El autor no aprueba su propio PR.
- Estrategia de merge recomendada: **Create a merge commit** (conserva los commits de cada autor).

## 5. Protección de ramas  [ACCIÓN HUMANA — requiere rol Admin]

> En cuentas gratuitas, la protección de ramas solo está disponible en repositorios **públicos**
> (o en privados con GitHub Pro/Team, por ejemplo mediante GitHub Education).

*Settings → Branches → Add classic branch protection rule* (repetir para `main` y `develop`):

1. **Branch name pattern:** `main` (luego `develop`)
2. ☑ **Require a pull request before merging**
   - ☑ Require approvals → **1**
   - ☑ Dismiss stale pull request approvals when new commits are pushed
3. ☑ **Require status checks to pass before merging**
   - ☑ Require branches to be up to date before merging
   - Checks obligatorios: los jobs del workflow **CI** (solo aparecen en el buscador después de
     su primera ejecución; la lista de jobs está en la sección *Integración continua* del README).
4. ☑ **Do not allow bypassing the above settings** (incluye administradores)
5. ☐ Allow force pushes · ☐ Allow deletions
6. **Create**

## 6. Versionado y releases (SemVer 2.0.0)

`MAJOR.MINOR.PATCH`: MAJOR = cambio incompatible, MINOR = funcionalidad compatible,
PATCH = corrección compatible.

| Versión | Contenido |
|---------|-----------|
| v1.0.0 | Núcleo + variante Básica + CI funcionando |
| v1.1.0 | Variante Premium + CD a GitHub Pages + validación de configuraciones |

Procedimiento de release (responsable: líder SCM):
1. Actualizar `CHANGELOG.md` (mover lo de *Unreleased* a la nueva versión) mediante PR a `develop`.
2. Abrir PR `develop → main`, obtener aprobación y CI en verde, hacer merge.
3. Crear y publicar el tag anotado desde `main`:
   ```bash
   git checkout main && git pull origin main
   git tag -a v1.0.0 -m "v1.0.0: núcleo + variante Básica + CI"
   git push origin v1.0.0
   ```
4. El workflow `release.yml` crea el GitHub Release con las notas del CHANGELOG y adjunta el
   sitio estático (.zip) y el paquete del código.
5. Sincronizar `develop` con un PR `main → develop`, para que incluya el merge commit del release.
