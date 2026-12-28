# 📋 Especificaciones: [Nombre del Proyecto]

> **Fase:** `/dbv-spec` (Especificación)
> **Estado:** En Definición / Validado
> **Última Revisión:** [Fecha]

---

## 🎯 1. Contexto y Objetivos
*Basado en la filosofía de "entender el problema antes de proponer la solución".*

- **Problema:** [Describe el dolor o necesidad que motiva este proyecto. ¿Qué está roto o qué falta?]
- **Objetivo (Éxito):** [¿Cómo sabremos que este proyecto ha tenido éxito? Define un resultado tangible.]

## 👥 2. Usuarios y Escenarios
*Identifica para quién construimos y en qué situaciones usarán el sistema.*

- **Perfil de Usuario:** [Ej: Desarrollador, Administrador de Hospital, Usuario final].
- **Escenarios Clave:**
  - *Escenario A:* [Ej: "El usuario necesita consultar el historial médico en menos de 2 segundos"].
  - *Escenario B:* [Ej: "El sistema debe alertar si hay una colisión de horarios"].

## ✨ 3. Funcionalidades Principales (Requisitos)
*El "Qué" del sistema. Estas tareas se trasladarán luego a `task.md`.*

*Cada requisito lleva un ID único e inmutable al inicio de su línea (`REQ-01`, `REQ-02`…; `RNF-01`… para los no funcionales). Se cita en el código y en los tests con la etiqueta `@spec REQ-01`, y `scripts/dbv-lint.py` avisa de los requisitos sin implementar o sin test. Reglas para evitar conflictos: el siguiente ID es el máximo + 1, nunca se renumera ni se reutiliza (un requisito retirado se tacha: `~~REQ-07~~`) y, en trabajo paralelo, cada rama reserva su rango de IDs.*

- [ ] **REQ-01 · Funcionalidad A:** [Descripción breve y criterio de aceptación].
- [ ] **REQ-02 · Funcionalidad B:** [Descripción breve y criterio de aceptación].
- [ ] **RNF-01 · Requisito no funcional:** [Ej: tiempo de respuesta, accesibilidad, privacidad].

## 🏗️ 4. Propuesta de Solución Técnica (Resumen)
*Enlace directo con `ARCHITECTURE.md`.*

- **Enfoque:** [Breve descripción de la solución técnica elegida].
- **Dependencias Críticas:** [Ej: API externa, Servidor MCP específico].
- **Oportunidades de Skills y MCPs**: [Analizar si el proyecto se beneficia de la creación de un servidor MCP local para conectar con la lógica interna, o de paquetes de habilidades dinámicas (skills/) para facilitar la orquestación del agente].
- **Sistema de Diseño:** Si el proyecto tiene interfaz de usuario, ver `docs/DESIGN.md` para tokens de color, tipografía y componentes. Se puede enriquecer opcionalmente mediante **Impeccable** (auditorías y critique de diseño) y **SkillUI** (ingeniería inversa de paletas y estilos). Ver `docs/DESIGN_ENRICHMENT.md` para más información.

### 4.1. Agent Readiness Checklist (Proyectos Web)
*Si la configuración de Agent Readiness (Web) está activa, documentar las tareas de descubrimiento e integración para agentes inteligentes:*
- [ ] **robots.txt**: Configurar con directiva `Content-Signal: ai-train=no, search=yes, ai-input=yes` y ruta al sitemap. Exponer el directorio del plugin.
- [ ] **llms.txt**: Crear mapa de contenidos en Markdown para agilizar la lectura semántica de la IA.
- [ ] **auth.md**: Describir los procesos de registro y acceso para los bots.
- [ ] **Metadatos en `.well-known/`**: Crear `api-catalog`, `oauth-protected-resource`, `oauth-authorization-server` y `http-message-signatures-directory`.
- [ ] **Agent Plugin**: Crear el paquete universal de herramientas y habilidades en `.well-known/agent-plugin/` (con manifiesto `plugin.json` y config `mcp.json` válidos según el estándar 1.0.0).
- [ ] **Negociación de Markdown y Links**: Configurar el enrutamiento para retornar texto plano Markdown con la cabecera `Accept: text/markdown` y definir la cabecera HTTP `Link` apuntando al plugin (`Link: </.well-known/agent-plugin/plugin.json>; rel="agent-plugin"; type="application/json"`).

### 4.2. Subsistema de IA Generativa de Escritorio (Proyectos Nativos / Híbridos)
*Solo si `project.config.md` declara `Desktop AI Assistant: Yes` (app de escritorio o híbrida con un copiloto de IA integrado). Si el campo no existe, se asume `No`.*
- [ ] **Arquitectura**: Adoptar el motor de 3 niveles (modelos locales, nube con clave en el llavero nativo del SO y agentes de suscripción vía ACP) descrito en `docs/AI_DESKTOP_ARCHITECTURE.md`.
- [ ] **Requisitos**: Incorporar a este documento el catálogo `RNF-IA.1..4` y `RF-IA-01..04` de `docs/templates/AI_SPECIFICATIONS.template.md` y adaptarlo al producto.
- [ ] **Ayuda al usuario**: Generar `docs/IA.md` y `docs/IA.en.md` a partir de `docs/templates/IA.template.md` e `IA.en.template.md` (en `/dbv-ship`).

## 🚫 5. Fuera de Alcance (Out of Scope)
*Vital para evitar el "scope creep" (crecimiento descontrolado del proyecto).*

- [ ] [Funcionalidad o aspecto que NO se abordará en esta fase/versión].

## ⚠️ 6. Riesgos y Mitigación
*Anticipar problemas es de ingenieros senior.*

- **Riesgo:** [Ej: La API externa tiene límites de tasa (Rate limiting)].
  - **Mitigación:** [Ej: Implementar un sistema de caché local].
- **Riesgo de Seguridad y Privacidad (IA/Datos):** [Ej: Fuga de secretos, inyección de código vulnerable por parte del agente, o alucinación de paquetes dependientes].
  - **Mitigación:** [Ej: Implementar hooks deterministas de pre-commit con escaneo de secrets como gitleaks, o auditoría obligatoria de dependencias en /dbv-code-simplify].
- **Riesgo de Consumo de Contexto de IA / Mal Rastreo de Bots:** [Ej: Los agentes inteligentes consumen demasiados tokens interpretando código HTML complejo o se pierden en los formularios de registro].
  - **Mitigación:** [Ej: Implementar un archivo llms.txt con el mapa web en Markdown y configurar la negociación dinámica de contenido en formato text/markdown].

## ❓ 7. Preguntas Abiertas
*Cosas que aún no sabemos o decisiones que dependen del usuario.*

- [ ] ¿Necesitamos soporte offline desde el primer día?
- [ ] ¿Qué volumen de datos esperamos manejar en el primer mes?

## 🧪 8. Criterios de Evaluación y Evals (No Deterministas)
*Define las rúbricas y métricas de calidad para evaluar la salida de componentes no deterministas (IA, prompts, etc.) integrados en la fase /test.*

- [ ] **Métricas de Output:** [Ej: Precisión de respuesta, conformidad de formato JSON, ausencia de alucinaciones].
- [ ] **Métricas de Trayectoria:** [Ej: Eficiencia en el uso de herramientas MCP, límite de llamadas a la API].

---
**Instrucción para la IA:** No pases a la fase `/dbv-plan` hasta que las "Preguntas Abiertas" críticas hayan sido resueltas o tengan un camino de solución definido.