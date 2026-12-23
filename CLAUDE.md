# Proyecto: libro "Aprende LangChain construyendo"

Libro-guía en **español** para aprender LangChain/LangGraph/LangSmith/Deep Agents en **Python**,
capítulo a capítulo, con un ejercicio práctico por capítulo que el lector resuelve y Claude revisa.
Temario en [README.md](README.md) (basado en https://academy.langchain.com/).

## Reglas

- **Nada obsoleto.** Antes de escribir código o explicar una API, consulta la documentación
  vigente con Context7 (servidor MCP en `.mcp.json`). IDs útiles:
  `/websites/langchain_oss_python_langchain` (LangChain), `/websites/langchain_oss` (todo OSS:
  LangGraph, Deep Agents), `/websites/langchain` (incluye LangSmith).
  Si el MCP no está cargado, usa la API REST:
  `curl -s -G https://context7.com/api/v1/websites/langchain_oss_python_langchain --data-urlencode "topic=..." --data-urlencode "tokens=3000"`
- No usar APIs heredadas: `LLMChain`, `initialize_agent`, `AgentExecutor`, `ConversationBufferMemory`,
  `langchain_community` para cosas que ya existen en paquetes de integración, imports de
  `langchain.schema`. Usar `init_chat_model`, `create_agent`, `langchain.messages`, `langchain.tools`.
- **Python solo con `uv`**: `uv add`, `uv run`, `uv sync`. Nunca `pip install`.
- **Modelos: solo gratuitos.** El lector usa un MacBook Pro M4 Pro con 24 GB:
  - LM Studio en local (API compatible con OpenAI, `http://localhost:1234/v1`).
  - OpenRouter con modelos `:free`.

  El código de los capítulos crea el modelo siempre con `book.create_model(**kwargs)`
  ([src/book/models.py](src/book/models.py)), que elige según `PROFILE=lmstudio|openrouter`.
  Nunca fijes un proveedor de pago. Ten en cuenta las limitaciones de los modelos pequeños: deja
  `max_tokens` holgado (modelos con razonamiento), evita la concurrencia alta (límite 429 en los
  modelos gratis) y no des por hecho que llega `usage_metadata` en streaming.
- Si un capítulo necesita una capacidad nueva del modelo (por ejemplo visión o embeddings), añade la
  prueba a `uv run check-connection` ([src/book/connection.py](src/book/connection.py)).
- Comandos en sintaxis de macOS/zsh (`cp`, `export`), no de PowerShell.
- **Nombres en inglés, explicaciones en español.** Carpetas, archivos, paquetes, funciones,
  variables, clases, variables de entorno, comandos de CLI y del chat van en inglés
  (`chapters/NN-topic/examples/`, `create_model`, `PROFILE`). La lectura de los capítulos, los
  comentarios, los docstrings y los textos que imprimen los programas van en español.

## Estructura de cada capítulo

`chapters/00-setup` es el entorno. En cada capítulo: `chapters/NN-topic/README.md` (lectura), `examples/` (scripts ejecutables con `uv run`),
`exercise/TASK.md` + plantilla con `TODO` + `tests/` que usan `GenericFakeChatModel`
(sin llamadas reales ni coste). Al terminar un capítulo, marcarlo ✅ en los tres sitios:
`README.md` (inglés), `README.es.md` (español) y el `status` del capítulo en `CHAPTERS` de
[docs/index.html](docs/index.html) (`"done" | "wip" | "todo"`; añade también `dir` para que enlace).

## Publicación en GitHub

- `README.md` en inglés (por defecto) y `README.es.md` en español, con enlace cruzado arriba.
  Los capítulos se escriben en español.
- `docs/index.html` es la guía interactiva bilingüe (EN por defecto, ES con `?lang=es`), un único
  archivo sin dependencias externas, servida con GitHub Pages desde `main` / `/docs`. Todo texto
  nuevo de la página va en los dos idiomas (`I18N`, y los pares `en`/`es` de cada dato).
- No subir `.env` (ya está en `.gitignore`).

## Cuando el lector pide "revisa el ejercicio"

1. Ejecuta `uv run pytest chapters/NN-*/exercise -q` y lee su código.
2. Revisa: corrección, uso idiomático de la API actual (contrastado con Context7), manejo de
   errores, claridad. Explica el *por qué* de cada observación; no reescribas su solución entera.
3. Escribe el resultado en `chapters/NN-*/exercise/REVIEW.md` (lo que está bien, qué mejorar,
   un reto extra opcional) y resume en el chat.
4. No escribas el capítulo siguiente hasta que el lector lo pida.
