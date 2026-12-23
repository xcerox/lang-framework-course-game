# Capítulo 1 — Modelos y mensajes

> **Objetivo:** entender qué pieza es cada cosa en el ecosistema LangChain, hablar con un modelo
> de lenguaje desde Python y dominar el "idioma" con el que todo LangChain se comunica: los
> **mensajes**. Todo lo que construyas después (agentes, grafos, multiagentes) se apoya en esto.
>
> **Tiempo estimado:** 1 h de lectura y ejemplos + 1–2 h de ejercicio.

---

## 1.1 El mapa del ecosistema

Antes de escribir código, ubícate. "LangChain" hoy es una familia de piezas:

| Pieza | Qué es | Cuándo la usas |
|-------|--------|----------------|
| **langchain** | Framework de alto nivel: modelos, mensajes, herramientas y `create_agent` | Casi siempre; es tu punto de entrada |
| **langchain-core** | Las abstracciones base (mensajes, runnables, herramientas) | Indirectamente; `langchain` la reexporta |
| **langchain-openai / -openrouter / -anthropic…** | Paquetes de integración, uno por proveedor | Para conectar con cada proveedor (usamos `-openai` para LM Studio y `-openrouter`) |
| **LangGraph** | Motor de bajo nivel para orquestar agentes como grafos con estado | Cuando necesitas control fino (Parte IV). `create_agent` ya corre sobre LangGraph |
| **LangSmith** | Plataforma de observabilidad, evaluación y despliegue | Para depurar y medir (Parte V) |
| **Deep Agents** | "Arnés" para agentes de larga duración (planificación, archivos, subagentes) | Tareas complejas y largas (Parte V) |

> ⚠️ **Si vienes de tutoriales antiguos:** `LLMChain`, `ConversationChain`, `initialize_agent`,
> `AgentExecutor` o `from langchain.schema import ...` son de la era 0.x. En LangChain 1.x ya no
> son el camino. Si ves esos nombres en un tutorial, está desactualizado.

## 1.2 Antes de empezar

Si aún no lo hiciste, completa el [Capítulo 0 — Preparación](../00-setup/README.md):
`uv sync`, `.env`, LM Studio y OpenRouter. Comprueba que todo está bien con
`uv run check-connection all`.

Cada script se ejecuta con `uv run archivo.py`, que usa automáticamente el `.venv` del proyecto.
Los ejemplos funcionan igual con los dos perfiles; para usar el otro:

```bash
PROFILE=openrouter uv run chapters/01-models-and-messages/examples/02_messages.py
```

## 1.3 Tu primer modelo: `init_chat_model`

```python
from langchain.chat_models import init_chat_model

model = init_chat_model("openrouter:z-ai/glm-5.3:free")
```

`init_chat_model` es la **fábrica universal** de modelos. El texto `"proveedor:modelo"` le dice
qué clase de integración crear (`ChatOpenRouter`, `ChatOpenAI`, `ChatAnthropic`…) sin que tengas
que importarla. Si el nombre del modelo contiene `:` o `/`, o prefieres ser explícito, pasa el
proveedor aparte:

```python
model = init_chat_model("z-ai/glm-5.3:free", model_provider="openrouter")
```

### Servidores compatibles con OpenAI (LM Studio)

Muchos servidores locales (LM Studio, vLLM, llama.cpp…) imitan la API de OpenAI. Para ellos se
usa la integración `openai` cambiando la URL:

```python
model = init_chat_model(
    "google/gemma-4-12b",              # el nombre que muestra LM Studio
    model_provider="openai",
    base_url="http://localhost:1234/v1",
    api_key="lm-studio",               # LM Studio no la valida, pero hay que pasar algo
)
```

Fíjate en lo que esto significa: **el código que llama al modelo no cambia** entre un modelo
local en tu Mac y uno remoto. Por eso, desde el ejemplo 2, creamos el modelo con
`book.create_model()`, una función de pocas líneas ([src/book/models.py](../../src/book/models.py))
que elige estos argumentos según `PROFILE`. El ejemplo 1 lo hace "a mano" para que lo veas.

### Parámetros del modelo

Se pasan como argumentos, igual en ambos perfiles:

```python
model = init_chat_model(
    "openrouter:z-ai/glm-5.3:free",
    temperature=0.7,   # aleatoriedad: 0 = más determinista
    max_tokens=1000,   # tope de longitud de la respuesta
    timeout=30,        # segundos antes de abortar
    max_retries=6,     # reintentos ante errores de red o 429 (6 es el valor por defecto)
)
```

La clave de API **no** se escribe en el código: la integración la lee de una variable de entorno
(`OPENROUTER_API_KEY`), que cargamos desde `.env` con `python-dotenv`.

> 💡 **Modelos que "piensan".** Gemma 4 y GLM 5.3 son modelos con razonamiento: pueden generar
> tokens de reflexión antes de la respuesta. Por eso conviene que `max_tokens` no sea muy bajo. Si
> lo es, la respuesta puede salir cortada o vacía. Más abajo verás cómo `content_blocks` separa el
> razonamiento (`reasoning`) del texto final (`text`) cuando el proveedor lo envía por separado.

▶️ Ejecuta: `uv run chapters/01-models-and-messages/examples/01_hello_model.py`
(y luego con `PROFILE=openrouter` delante, y compara `type(model)`).

## 1.4 `invoke`: pregunta y respuesta

```python
response = model.invoke("¿Por qué los loros tienen plumas de colores?")
```

`invoke` envía la petición, **espera** a que termine la generación y devuelve un `AIMessage`.
Lo que más vas a usar de él:

| Atributo | Contenido |
|----------|-----------|
| `response.text` | El texto de la respuesta, listo para imprimir |
| `response.content_blocks` | La respuesta como lista de bloques tipados (`text`, `reasoning`, `tool_call`, `image`…), con el **mismo formato para cualquier proveedor** |
| `response.usage_metadata` | Tokens consumidos: `input_tokens`, `output_tokens`, `total_tokens` |
| `response.response_metadata` | Datos crudos del proveedor (nombre del modelo, motivo de parada…) |

> 💡 `content_blocks` es una de las novedades clave de LangChain 1.x. Antes, `content` podía ser
> un string o una lista con formatos distintos según el proveedor. Ahora tienes una vista
> estándar. Úsala cuando necesites algo más que el texto (razonamiento, llamadas a herramientas).

## 1.5 Mensajes: el idioma de LangChain

Un chat model no recibe "un texto": recibe una **lista de mensajes**, cada uno con un rol.

| Clase (`langchain.messages`) | Rol | Para qué |
|------------------------------|-----|----------|
| `SystemMessage` | `system` | Instrucciones de comportamiento: personalidad, reglas, formato |
| `HumanMessage` | `user` | Lo que dice el usuario |
| `AIMessage` | `assistant` | Lo que respondió el modelo |
| `ToolMessage` | `tool` | Resultado de ejecutar una herramienta (capítulo 2) |

```python
from langchain.messages import SystemMessage, HumanMessage, AIMessage

conversation = [
    SystemMessage("Eres un traductor de español a inglés. Responde solo con la traducción."),
    HumanMessage("Me encanta programar."),
    AIMessage("I love programming."),
    HumanMessage("Me encanta construir aplicaciones."),
]
response = model.invoke(conversation)   # -> AIMessage("I love building applications.")
```

También existe el formato diccionario, equivalente (y útil cuando los datos vienen de JSON):

```python
conversation = [
    {"role": "system", "content": "Eres un traductor..."},
    {"role": "user", "content": "Me encanta programar."},
]
```

Cuando pasas un string a `invoke`, LangChain lo convierte en un único `HumanMessage`.

### La idea más importante del capítulo: el modelo no tiene memoria

Cada llamada a `invoke` es **independiente**. El modelo no recuerda nada de la llamada anterior.
La "memoria" de un chat es simplemente que **tú** reenvías toda la conversación cada vez:

```
turno 1:  [System, Human₁]                      -> AI₁
turno 2:  [System, Human₁, AI₁, Human₂]         -> AI₂
turno 3:  [System, Human₁, AI₁, Human₂, AI₂, Human₃] -> AI₃
```

Consecuencias que debes interiorizar:

- El coste en tokens de entrada **crece en cada turno** (reenvías todo el historial).
- Si quitas un mensaje de la lista, para el modelo "nunca ocurrió".
- Puedes "fabricar" historial (como el `AIMessage` del ejemplo de traducción) para enseñarle al
  modelo un patrón: esto se llama *few-shot prompting*.

En el capítulo 4 LangChain gestionará esto por ti con *checkpointers*; en el ejercicio de este
capítulo lo harás a mano para entenderlo de verdad.

▶️ Ejecuta: `uv run chapters/01-models-and-messages/examples/02_messages.py`

## 1.6 `stream`: respuesta token a token

`invoke` te hace esperar a que acabe toda la respuesta. Para una interfaz de chat se siente
mejor ver el texto aparecer poco a poco:

```python
for chunk in model.stream("¿De qué color es el cielo?"):
    print(chunk.text, end="", flush=True)
```

Cada `chunk` es un `AIMessageChunk`. Lo interesante: **los chunks se pueden sumar** con `+` y el
resultado es un mensaje completo, igual que el que devolvería `invoke`:

```python
full = None
for chunk in model.stream("¿De qué color es el cielo?"):
    full = chunk if full is None else full + chunk
print(full.text)
```

> ⚠️ Los chunks individuales no traen `usage_metadata`; la información de tokens, si el proveedor
> la envía, llega en algún chunk (normalmente el último) y aparece al sumarlos. **No todos los
> servidores la envían en streaming** (compruébalo con LM Studio frente a OpenRouter). Tu código
> debe tolerar que `usage_metadata` sea `None`.

▶️ Ejecuta: `uv run chapters/01-models-and-messages/examples/03_streaming.py`

## 1.7 `batch`: muchas peticiones en paralelo

Cuando tienes varias entradas independientes, `batch` las envía en paralelo y devuelve las
respuestas **en el mismo orden**:

```python
questions = ["Capital de Francia", "Capital de Japón", "Capital de Perú"]
answers = model.batch(questions, config={"max_concurrency": 3})
```

`max_concurrency` limita cuántas peticiones simultáneas se hacen (útil para no chocar con los
límites de tu proveedor). También existe `batch_as_completed`, que entrega cada respuesta en
cuanto termina, sin respetar el orden.

> En LM Studio, tu Mac atiende las peticiones con un único modelo cargado, así que el paralelismo
> gana poco. En OpenRouter gratis, demasiada concurrencia provoca errores `429`. `batch` brilla
> con proveedores de pago con límites holgados, pero la API es la misma.

`invoke`, `stream` y `batch` (y sus versiones async `ainvoke`, `astream`, `abatch`) forman la
interfaz común de casi todo en LangChain: modelos, agentes y grafos se llaman igual.

▶️ Ejecuta: `uv run chapters/01-models-and-messages/examples/04_batch.py`

---

## Resumen

- `init_chat_model("proveedor:modelo")` crea cualquier modelo; el proveedor es un detalle de config.
- `invoke` → `AIMessage` completo; `stream` → chunks sumables; `batch` → paralelo y ordenado.
- La conversación es una **lista de mensajes** con roles. El modelo no recuerda nada: el
  historial lo envías tú en cada llamada.
- `.text` para el texto, `.content_blocks` para la vista estándar, `.usage_metadata` para tokens.

## Autoevaluación

Responde sin mirar (las comentamos en la revisión):

1. ¿Qué pasa si en el turno 3 de un chat solo envías `[SystemMessage, HumanMessage₃]`?
2. ¿Por qué el coste de un chat largo crece aunque los mensajes del usuario sean cortos?
3. ¿En qué se diferencia el resultado de sumar todos los chunks de `stream` del de `invoke`?
4. Tienes 200 reseñas que clasificar. ¿`invoke` en un bucle, `stream` o `batch`? ¿Por qué?
5. ¿Para qué sirve meter un `AIMessage` inventado por ti en la lista de mensajes?

## Ejercicio

👉 [exercise/TASK.md](exercise/TASK.md) — un chat de terminal con historial,
streaming y contador de tokens.

## Fuentes (documentación oficial vigente)

- Modelos: https://docs.langchain.com/oss/python/langchain/models
- Mensajes: https://docs.langchain.com/oss/python/langchain/messages
- Instalación: https://docs.langchain.com/oss/python/langchain/install
- OpenRouter en LangChain: https://docs.langchain.com/oss/python/integrations/chat/openrouter
- API compatible con OpenAI de LM Studio: https://lmstudio.ai/docs/developer/openai-compat
