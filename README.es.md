# Aprende LangChain construyendo

[English](README.md) · **Español** · 🌐 [Guía interactiva](https://TU-USUARIO.github.io/TU-REPO/?lang=es) ([código](docs/index.html))

Libro-guía práctico para aprender el ecosistema LangChain **en Python**, con la API vigente
(LangChain 1.x, LangGraph 1.x), siguiendo el orden de los cursos de
[LangChain Academy](https://academy.langchain.com/).

> Versiones con las que se escribió: `langchain 1.7.1`, `langchain-core 1.9.6`, `langgraph 1.3.5`,
> `langchain-openai 1.8.11`, `langchain-openrouter 0.3.1` (diciembre 2026). Todo el código se contrasta con la documentación oficial vía **Context7**
> antes de escribirse, para no aprender APIs obsoletas (`LLMChain`, `initialize_agent`, LCEL
> como centro de todo, etc. ya no son el camino recomendado).

---

## Cómo se usa este libro

Cada capítulo tiene la misma forma:

```
chapters/NN-topic/
├── README.md        ← la lectura (teoría corta + código explicado)
├── examples/        ← scripts que ejecutas mientras lees
└── exercise/
    ├── TASK.md ← qué tienes que construir
    ├── *.py         ← plantilla con TODOs (aquí escribes TÚ)
    └── tests/       ← tests que validan tu solución (sin gastar tokens)
```

El ciclo de trabajo:

1. **Lee** el `README.md` del capítulo.
2. **Ejecuta** los ejemplos: `uv run chapters/01-models-and-messages/examples/01_hello_model.py`
   (con LM Studio por defecto, o con `PROFILE=openrouter` delante)
3. **Resuelve** el ejercicio rellenando los `TODO`.
4. **Valida**: `uv run pytest chapters/01-models-and-messages/exercise`
5. **Pide revisión**: dile a Claude *"revisa el ejercicio del capítulo 1"*. La revisión mira
   corrección, uso idiomático de la API actual y diseño, y deja notas en `exercise/REVIEW.md`.
6. Responde las preguntas de autoevaluación del final del capítulo antes de pasar al siguiente.

## Preparación (una sola vez)

Todo el libro corre **gratis**, con dos motores intercambiables:

- **LM Studio**: modelos locales en el Mac (MacBook Pro M4 Pro, 24 GB).
- **OpenRouter**: modelos remotos `:free`.

Guía completa en el [Capítulo 0](chapters/00-setup/README.md). Resumen:

```bash
uv sync                      # crea .venv con Python 3.12 y todas las dependencias
cp .env.example .env         # elige PROFILE y pon tu OPENROUTER_API_KEY
lms server start             # con un modelo cargado en LM Studio
uv run check-connection all # verifica invoke, stream, herramientas y salida estructurada
```

`uv` gestiona Python por ti: no necesitas instalarlo aparte. Para añadir paquetes usa
`uv add paquete` (nunca `pip install`). Para usar el otro motor en un solo comando:
`PROFILE=openrouter uv run ...`

---

## Temario

Estado: ✅ escrito · 🚧 en curso · ⬜ pendiente

### Parte I — LangChain: el agente (≈ *Introduction to LangChain – Python*)

| # | Capítulo | Proyecto del capítulo | Estado |
|---|----------|----------------------|--------|
| 0 | Preparación: uv, LM Studio en el Mac, OpenRouter gratis | `check-connection` en verde con ambos perfiles | ✅ |
| 1 | Modelos y mensajes: `init_chat_model`, `invoke`, `stream`, `batch` | Chat de terminal con historial y contador de tokens | ✅ |
| 2 | Herramientas (`@tool`) y tu primer agente con `create_agent` | Asistente con calculadora y reloj | ⬜ |
| 3 | Salida estructurada (Pydantic, `ToolStrategy`, `with_structured_output`) | Extractor de datos de facturas/correos | ⬜ |
| 4 | Memoria de corto plazo: checkpointers y `thread_id` | Chat con memoria por usuario | ⬜ |
| 5 | Mensajes multimodales (imágenes, PDF) | Lector de recibos desde imagen | ⬜ |
| 6 | **Proyecto integrador:** Chef personal | Agente que planifica recetas con lo que hay en la nevera | ⬜ |

### Parte II — Agentes avanzados

| # | Capítulo | Proyecto | Estado |
|---|----------|----------|--------|
| 7 | MCP: conectar herramientas externas | Agente que usa un servidor MCP | ⬜ |
| 8 | Contexto y estado del agente (`context_schema`, estado custom) | Agente que conoce al usuario | ⬜ |
| 9 | Sistemas multiagente (subagentes como herramientas, handoffs) | **Organizador de bodas** multiagente | ⬜ |

### Parte III — Agentes listos para producción

| # | Capítulo | Proyecto | Estado |
|---|----------|----------|--------|
| 10 | Middleware: qué es y cómo escribir el tuyo | Middleware de logging y límites | ⬜ |
| 11 | Conversaciones largas (resumen, recorte de mensajes) | — | ⬜ |
| 12 | Human-in-the-loop (interrupciones y aprobaciones) | — | ⬜ |
| 13 | Agentes dinámicos (modelo/prompt/herramientas según contexto) | **Asistente de email** con aprobación humana | ⬜ |

### Parte IV — LangGraph: control total (≈ *Introduction to LangGraph – Python*)

| # | Capítulo | Proyecto | Estado |
|---|----------|----------|--------|
| 14 | Grafos: estado, nodos, aristas, router | Clasificador de tickets | ⬜ |
| 15 | Estado y reducers, múltiples esquemas | — | ⬜ |
| 16 | Streaming, breakpoints, editar estado, time travel | — | ⬜ |
| 17 | Paralelismo, subgrafos, map-reduce | **Asistente de investigación** | ⬜ |
| 18 | Memoria de largo plazo con `Store` | Agente que recuerda preferencias | ⬜ |

### Parte V — LangSmith y Deep Agents

| # | Capítulo | Proyecto | Estado |
|---|----------|----------|--------|
| 19 | Observabilidad: trazas y Studio | Depurar el agente del cap. 13 | ⬜ |
| 20 | Evaluación: datasets, experimentos, evaluadores | Suite de evals para tu agente | ⬜ |
| 21 | Deep Agents: planificación, filesystem, subagentes | **Asistente de ventas** de larga duración | ⬜ |
| 22 | Despliegue (Agent Server) | Desplegar uno de tus agentes | ⬜ |

El temario es vivo: se ajusta según cómo te vaya en cada capítulo.

---

## La guía interactiva

[`docs/index.html`](docs/index.html) es una página autocontenida (sin dependencias ni compilación)
con el mapa del ecosistema explorable, el cambio entre los dos motores, un simulador de cómo crecen
los tokens con el historial, demos de `invoke` / `stream` / `batch`, el temario y una
autoevaluación. Está en inglés por defecto y cambia a español con un clic (o con `?lang=es`).

GitHub muestra los `.html` como código fuente. Para verla como página:

- **GitHub Pages** (gratis, sin servidor): *Settings → Pages → Build and deployment → Deploy from a
  branch → `main` / `/docs`*. Quedará en `https://TU-USUARIO.github.io/TU-REPO/`.
- **En local**: abre `docs/index.html` en cualquier navegador.
