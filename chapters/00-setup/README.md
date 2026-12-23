# Capítulo 0 — Preparación: tu Mac, LM Studio y OpenRouter

> **Objetivo:** dejar listos dos "motores" para todo el libro, sin gastar dinero:
>
> - **LM Studio**: modelos que corren **en tu MacBook Pro M4 Pro (24 GB)**. Sin internet,
>   sin límites, sin coste.
> - **OpenRouter**: modelos **remotos gratuitos** (sufijo `:free`). Sirven para probar
>   conexiones reales con APIs externas y comparar con tu modelo local.
>
> Cambiar de uno a otro es cambiar **una variable**: `PROFILE`.

---

## 0.1 Herramientas base

```bash
# uv (si no lo tienes): gestiona Python, entornos y dependencias
curl -LsSf https://astral.sh/uv/install.sh | sh

# En la carpeta del libro:
uv sync               # instala Python 3.12 + dependencias en .venv
cp .env.example .env  # tu configuración local (no se sube a git)
```

> Si copiaste el proyecto desde otro ordenador, borra antes la carpeta `.venv`
> (`rm -rf .venv`): los entornos virtuales no se pueden mover entre sistemas operativos.
> `uv sync` la recrea en segundos a partir de `uv.lock`, con exactamente las mismas versiones.

## 0.2 LM Studio en tu Mac

1. Instala LM Studio desde https://lmstudio.ai y ábrelo una vez (esto instala también el CLI `lms`).
2. Descarga un modelo. En Apple Silicon elige la variante **MLX** cuando exista (aprovecha mejor
   el chip M4). Puedes usar la pestaña *Discover* o la terminal:

   ```bash
   lms get google/gemma-4-12b
   lms ls                       # lista lo descargado; copia el nombre EXACTO
   ```

3. Carga el modelo y arranca el servidor:

   ```bash
   lms load google/gemma-4-12b --context-length=16384
   lms server start             # sirve en http://localhost:1234/v1
   ```

4. Pon ese nombre en `.env` (`LMSTUDIO_MODEL=...`) y verifica: `uv run check-connection`

### ¿Qué modelo elegir con 24 GB?

La memoria es **unificada**: la comparten macOS, tus apps y el modelo. macOS reserva para la
GPU aproximadamente 2/3 del total, unos **16 GB útiles** para el modelo y su contexto. Los
tamaños son los que muestra LM Studio (diciembre 2026):

| Modelo (`LMSTUDIO_MODEL`) | Descarga | Para qué |
|---------------------------|---------:|----------|
| `google/gemma-4-12b` | ~7.4 GB | **Recomendado por defecto.** Buen equilibrio; herramientas, visión (cap. 5) y razonamiento |
| `google/gemma-4-e4b` | ~5.9 GB | El más rápido; ideal para iterar en los ejercicios |
| `google/gemma-4-26b-a4b` | ~15.6 GB | El de más calidad que cabe (MoE: rápido pese al tamaño). Justo de memoria: cierra apps pesadas y usa contexto ≤ 16k |

Busca el **icono del martillo** en LM Studio: indica que el modelo tiene soporte nativo de
*tool use*, que necesitarás desde el capítulo 2. Otras familias con herramientas que caben:
Qwen 3.5 (9B), Ministral 3 (8B/14B), Granite 4.1 (8B) y gpt-oss 20B.

> 💡 **El contexto también consume memoria.** `--context-length` reserva memoria para la
> conversación (la *KV cache*). 16k sobra para el libro; los agentes de la Parte V pueden pedir más.

### Cómo se conecta LangChain con LM Studio

LM Studio expone una API **compatible con la de OpenAI**. Por eso no hay un paquete
`langchain-lmstudio`: usamos la integración `openai` cambiando la URL. La documentación oficial
de LangChain recomienda exactamente esto para cualquier servidor compatible:

```python
model = init_chat_model(
    "google/gemma-4-12b",
    model_provider="openai",
    base_url="http://localhost:1234/v1",
    api_key="lm-studio",   # LM Studio no la comprueba, pero el cliente necesita alguna
)
```

## 0.3 OpenRouter gratis

1. Crea una cuenta en https://openrouter.ai y una clave en https://openrouter.ai/keys.
2. Ponla en `.env` como `OPENROUTER_API_KEY`.
3. Verifica: `uv run check-connection openrouter`

Aquí sí hay paquete dedicado, `langchain-openrouter` (ya instalado), y `init_chat_model` lo
reconoce con el prefijo `openrouter:`:

```python
model = init_chat_model("openrouter:z-ai/glm-5.3:free")
```

Modelos gratuitos con herramientas y salida estructurada (revisados el 22-12-2026 en la API de
OpenRouter; la lista cambia a menudo):

| `OPENROUTER_MODEL` | Notas |
|--------------------|-------|
| `z-ai/glm-5.3:free` | **Por defecto.** Modelo grande y capaz, con 1M de contexto |
| `google/gemma-4-31b-it:free` | Hermano mayor del que usas en local: útil para comparar |
| `google/gemma-4-26b-a4b-it:free` | El mismo modelo que puedes correr en tu Mac |
| `openrouter/free` | OpenRouter elige un modelo gratuito disponible (puede cambiar entre llamadas) |

Para ver la lista actual:
`curl -s https://openrouter.ai/api/v1/models | grep -o '"id":"[^"]*:free"'`

> ⚠️ **Límites del plan gratuito.** Los modelos `:free` tienen un límite por minuto y un tope
> diario de peticiones. `check-connection` te muestra cuántas te quedan hoy. Si recibes un error
> `429`, espera un poco: `create_model()` ya reintenta automáticamente. Para iterar mucho
> (ejercicios, tests manuales), usa LM Studio; reserva OpenRouter para validar.

> 🔒 Los proveedores gratuitos pueden usar tus prompts para entrenar modelos. No les envíes
> datos personales ni de trabajo.

## 0.4 Cambiar de perfil

En `.env` el perfil por defecto es `PROFILE=lmstudio`. Para un comando concreto:

```bash
PROFILE=openrouter uv run chapters/01-models-and-messages/examples/01_hello_model.py
```

Todo el código del libro crea el modelo con `create_model()`, una función muy corta que puedes
leer en [src/book/models.py](../../src/book/models.py). Lee el perfil y llama a
`init_chat_model` con los argumentos adecuados. Así el código de cada capítulo es idéntico para
los dos perfiles.

## 0.5 Checklist

Ejecuta `uv run check-connection all` y comprueba que ambos perfiles pasan las cinco pruebas:

- servidor / cuenta
- `invoke`
- `stream`
- herramientas
- salida estructurada

```text
=== lmstudio · google/gemma-4-12b ===
  ✅ servidor / cuenta → 1 modelo(s) disponibles
  ✅ invoke (0.8s) → 'OK' · tokens: {...}
  ✅ stream ...
  ✅ herramientas (cap. 2) → sumar({'a': 1234, 'b': 4321})
  ✅ salida estructurada (cap. 3) → Ciudad(nombre='Tokio', pais='Japón')
```

Si un modelo local falla en *herramientas* o *salida estructurada*, no es culpa de tu código:
los modelos pequeños son menos fiables en eso. Prueba otro de la tabla. Que el libro funcione
con modelos modestos es parte del aprendizaje: verás qué cosas exigen un modelo mejor.

👉 Siguiente: [Capítulo 1 — Modelos y mensajes](../01-models-and-messages/README.md)
