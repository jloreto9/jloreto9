# Plan Técnico — Actualización Integral del CV ATS Trilingüe y Portafolio GitHub (`001-ats-cv-portfolio-refresh`)

## 1. Arquitectura y Escalera Ponytail

- **Peldaño aplicado:** Reutilizar la arquitectura existente de fuente única (`index.html`) + herramientas ya instaladas (`playwright` Chromium + `pypdf`) sin agregar frameworks JS, generadores externos ni dependencias nuevas.
- **Edición directa en fuente de verdad:** Se edita directamente `index.html` preservando intacta la imagen base64 actual (sin scripts temporales de parcheo).
- **Un único script permanente de build + verificación:** `scripts/build_and_verify_pdfs.py` reemplaza exportaciones manuales propensas a error y deja una prueba automatizada runnable para cada actualización futura.

## 2. Archivos Afectados

| Archivo | Acción | Responsabilidad |
|---|---|---|
| `specs/001-ats-cv-portfolio-refresh/{spec,plan,tasks,implementation}.md` | Crear | Trazabilidad Spec-Kit canónica |
| `index.html` | Modificar | CV trilingüe ATS (ES/EN/FR), CSS `@media print` sin foto, 4 proyectos estrella, refuerzo financiero, accesibilidad WCAG AA y `?lang=` |
| `scripts/build_and_verify_pdfs.py` | Crear | Renderizado headless Chromium → `cv-{es,en,fr}.pdf` + suite de auditoría ATS (`pypdf`) + auditoría de privacidad sobre `README.md` |
| `cv-es.pdf`, `cv-en.pdf`, `cv-fr.pdf` | Regenerar | PDFs ATS Letter 2 páginas exactas, 0 imágenes, texto vectorial lineal |
| `README.md` | Modificar | Perfil GitHub extendido sincronizado y libre de URLs privadas / nombres prohibidos |

## 3. Diseño de Paginación y CSS ATS

- **Tamaño de página:** `@page { size: letter; margin: 0.4in 0.46in; }` (612 × 792 pt).
- **Distribución esperada:**
  - **Página 1:** Header sin foto (con URLs visibles limpias) → Perfil Profesional → Habilidades Técnicas (4 categorías densas en keywords) → Experiencia Profesional (Grupo Ramos: Head of BI & Management Control + Data Scientist Financial Control).
  - **Página 2:** `.page-break` limpio antes de Duran Industrial SRL → Proyectos Destacados (4 proyectos estrella con 2 bullets cada uno) → Formación Académica → Certificaciones Profesionales → Idiomas.
- **Craft Floor (`impeccable.md`):** Contraste ≥ 4.5:1, `::selection` y `:focus-visible` en `#0F5132`, landmarks semánticos (`nav`, `main`, `header`, `section`), `aria-pressed` y actualización de `document.documentElement.lang`.

## 4. Estrategia de Verificación

1. **Suite automatizada (`scripts/build_and_verify_pdfs.py`):**
   - Exactitud de páginas (`== 2`) y 0 imágenes (`== 0`) en los 3 PDFs.
   - Orden secuencial de encabezados ATS en cada idioma.
   - Presencia de keywords críticas (Finanzas + Data + IA + Full-Stack) y URLs visibles.
   - Cero fugas de español en `cv-en.pdf` y `cv-fr.pdf`.
   - Cero términos/URLs prohibidos en PDFs, `index.html` y `README.md`.
2. **Inspección visual:** Capturas en directorio `scratch` de Antigravity (fuera del repo) para desktop 1280px, móvil 390px y páginas 1–2 de los PDFs renderizados.

## 5. Plan de Rollback

- Estado base limpio en `main` (`3008845`). Reversión instantánea mediante `git checkout -- .` antes del commit o `git revert <commit>` tras el push.
