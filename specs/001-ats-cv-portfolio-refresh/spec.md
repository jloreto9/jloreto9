# Especificación Funcional — Actualización Integral del CV ATS Trilingüe y Portafolio GitHub (`001-ats-cv-portfolio-refresh`)

- **Repositorio:** `jloreto9` (`https://jloreto9.github.io/jloreto9/`)
- **Fecha:** 2026-12-25
- **Estado:** Aprobado

---

## 1. Propósito y Posicionamiento Objetivo

Actualizar la fuente única de verdad del currículo trilingüe (`index.html`), los tres PDFs descargables (`cv-es.pdf`, `cv-en.pdf`, `cv-fr.pdf`) y el perfil público de GitHub (`README.md`) para reflejar el portafolio construido entre agosto y diciembre de 2026 bajo un posicionamiento estratégico de alto valor diferencial:

> **AI Data Scientist · Modelado Financiero (FMVA®) · Líder BI & Control de Gestión · Full-Stack AI Builder**

La narrativa combina de forma equilibrada y deliberada:
1. **Finanzas Corporativas y Control Financiero (diferenciador clave):** FMVA® (CFI), FP&A, P&L, EBITDA, Margen Comercial, Presupuesto Jerárquico AF (IPF/EWMA con reconciliación ≤ RD$ 1), Capital de Trabajo/FEG% y Finanzas de Comercio Exterior.
2. **Econometría, Inferencia Causal & Data Science a Escala:** Difference-in-Differences (DiD), Synthetic Control, CausalImpact, Granger Causality, Forecasting Jerárquico (Prophet, ARIMA, LSTM), Clustering (K-Means, Hierarchical, PCA) y Simulaciones Monte Carlo.
3. **Ingeniería de IA, Agentes Autónomos & Full-Stack en Producción:** LLM APIs (Anthropic Claude, OpenAI, Gemini), orquestación multi-agente (n8n, FastAPI, MCP, OpenBot, Playwright), Next.js 16, React 19, TypeScript, Supabase (PostgreSQL + RLS) y Docker/Traefik.

---

## 2. Requerimientos Funcionales (FR)

- **FR-01 — Fuente Única Trilingüe (`index.html`):** Mantener ES, EN y FR dentro de `index.html` con cambio instantáneo en cliente, soporte por parámetro URL (`?lang=es|en|fr`), actualización dinámica de `<html lang="...">`, `<title>` y `aria-pressed`.
- **FR-02 — Foto Solo en Vista Web:** Conservar la foto de perfil actual en `@media screen` y ocultarla completamente en `@media print` para que los 3 PDFs tengan **0 imágenes embebidas**.
- **FR-03 — Formato ATS Estricto de 2 Páginas:** Cada PDF (`cv-es.pdf`, `cv-en.pdf`, `cv-fr.pdf`) debe renderizar exactamente **2 páginas US Letter (8.5 × 11 in)**, en **1 columna lineal**, con texto vectorial seleccionable, encabezados ATS estándar por idioma y **URLs visibles en texto plano** (`linkedin.com/in/jorgeloreto`, `github.com/jloreto9`, `jloreto9.github.io/jloreto9/`, `republicaraquistapp.com`).
- **FR-04 — Paridad Trilingüe Total (Cero Fugas de Idioma):** Corregir todas las etiquetas, títulos de proyectos, fechas y textos de enlace para que `cv-en.pdf` sea 100% inglés y `cv-fr.pdf` sea 100% francés.
- **FR-05 — 4 Proyectos Estrella en el CV de 2 Páginas:**
  1. *República Caraquista Web/PWA & LIDOM 360* (Next.js 16, React 19, TypeScript, Tailwind CSS, Supabase, Python, MLB Stats API, Web Push VAPID, Tango RE24, ELO, Monte Carlo, Android TWA).
  2. *OROSKIN — Plataforma SaaS/PWA Clínica & Estética (EHR & POS)* (Next.js 16, React 19, TypeScript, Supabase PostgreSQL + RLS, Expediente 360°, Consentimientos SHA-256 Leyes 126-02 y 172-13, Caja/POS e inventario trazable).
  3. *Superhub Autónomo de Agentes IA & Orquestación Multi-Agente* (FastAPI, n8n 40 nodos, Docker, PostgreSQL, Anthropic Claude, OpenAI/Whisper, Playwright, MCP, OpenBot).
  4. *Data Warehouse Histórico Deportivo (1939–2026) & API REST de Solo Lectura* (Python, FastAPI, PostgreSQL 16 con esquema `raw` gzip y `core` de 25 tablas normalizadas, roles de mínimo privilegio, Traefik TLS y `X-API-Key`).
- **FR-06 — Refuerzo de Experiencia, Educación y Certificaciones:** Mantener vigentes fechas, cargos, Maestría UNINI (`2025 — Presente`) y las 4 certificaciones (DataCamp AI Engineer 2026, CFI FMVA® 2026, DataCamp DS 2025, DataCamp DA 2024), reforzando la terminología financiera y de impacto cuantificable en Grupo Ramos y Duran Industrial SRL.
- **FR-07 — Sincronización de `README.md`:** Actualizar el perfil de GitHub con el posicionamiento financiero + AI Builder, el Tech Stack completo y el catálogo extendido de proyectos (incluyendo Eisenhower 360, Vision 360, MLB Intelligence Suite, Grupo Ramos y BuscaTuFamilia).

---

## 3. Invariantes de Privacidad y Restricciones (No Negociables)

- **INV-01 — Prohibición Absoluta de Nombre/Fuente del Crawler:** Cero menciones de `"Pelota Binaria"` ni `pelotabinaria.com.ve` en `index.html`, PDFs o `README.md`.
- **INV-02 — Política Estricta de Enlaces Externos:** Ningún enlace a proyectos privados (`oroskin.vercel.app`, `lidom-360.vercel.app`, `srv929207.hstgr.cloud`, etc.) ni URLs externas de apps en `README.md` o CV. Los únicos enlaces externos de proyectos permitidos son **`github.com/jloreto9/...`** y **`republicaraquistapp.com`** (además de enlaces estándar de contacto: `jloreto9.github.io/jloreto9/`, `linkedin.com/in/jorgeloreto`, `mailto:jloreto9@gmail.com` y credencial CFI FMVA®).
- **INV-03 — Cero Imágenes en PDFs ATS:** `sum(len(p.images) for p in reader.pages) == 0` en los 3 PDFs.
- **INV-04 — Exactamente 2 Páginas por PDF:** `len(reader.pages) == 2` en `cv-es.pdf`, `cv-en.pdf` y `cv-fr.pdf`.
- **INV-05 — Cero Dependencias Nuevas:** Reutilizar herramientas ya instaladas (`playwright`, `pypdf`, stdlib Python).

---

## 4. Criterios de Aceptación

1. El script verificador `scripts/build_and_verify_pdfs.py` regenera `cv-es.pdf`, `cv-en.pdf` y `cv-fr.pdf` desde `index.html` y pasa el 100% de las aserciones ATS, de idioma y de privacidad.
2. `README.md` pasa la auditoría de privacidad (0 términos prohibidos, 0 URLs no autorizadas).
3. Inspección visual confirma: foto visible y diseño pulido en web; 0 foto y balance limpio de 2 páginas en PDF sin desbordes ni huérfanos.
4. Cambios versionados en `main` con commit convencional en español y push exitoso a `origin/main`.
