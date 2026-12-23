# Ejercicio 1 — Chat de terminal con memoria "a mano"

Vas a construir un chat que se ejecuta en la terminal y que conversa con el modelo configurado en
tu `.env`. Sin agentes, sin checkpointers: **tú** gestionas el historial. Es la mejor forma de
entender qué hace LangChain por debajo cuando, más adelante, lo automatice.

```text
$ uv run chapters/01-models-and-messages/exercise/chat.py
Chat listo (lmstudio · google/gemma-4-12b). Comandos: /tokens /history /reset /quit
tú> Hola, me llamo Ana
ia> ¡Hola, Ana! ¿En qué puedo ayudarte?
tú> ¿Cómo me llamo?
ia> Te llamas Ana.
tú> /tokens
Entrada: 58 · Salida: 19 · Total: 77
tú> /reset
Historial borrado (se conserva el system prompt).
tú> /quit
```

## Requisitos

Trabaja en [chat.py](chat.py). Las firmas ya están escritas; rellena los `TODO`.

1. **`create_history(system_prompt)`** → lista que empieza con un `SystemMessage`.
2. **`send(model, history, text, on_token=None)`**
   - Añade el `HumanMessage` al historial y llama al modelo **con `stream`** (no `invoke`)
     pasándole el historial completo.
   - Por cada chunk, si `on_token` no es `None`, llámalo con el texto del chunk (así la terminal
     imprime en vivo, pero la función es testeable sin terminal).
   - Suma los chunks, añade la respuesta completa al historial y devuélvela.
   - **Si el modelo lanza una excepción**, el historial debe quedar **exactamente como estaba**
     (sin el `HumanMessage` huérfano) y la excepción debe propagarse.
3. **`reset_history(history)`** → deja solo el `SystemMessage` inicial (modifica la lista en sitio).
4. **`TokenCounter`** con `record(message)` que acumula `input_tokens`, `output_tokens` y `total_tokens` a
   partir de `usage_metadata`. Debe tolerar que `usage_metadata` sea `None`.
5. **`main()`**: el bucle de terminal con los comandos `/tokens`, `/history` (muestra rol y los
   primeros 60 caracteres de cada mensaje), `/reset` y `/quit`. Si `send` falla, muestra el
   error y sigue el chat (no debe cerrarse). `Ctrl+C` también sale limpiamente.

## Cómo validarlo

```bash
uv run pytest chapters/01-models-and-messages/exercise -v     # tests, sin gastar tokens
uv run chapters/01-models-and-messages/exercise/chat.py        # con LM Studio
PROFILE=openrouter uv run chapters/01-models-and-messages/exercise/chat.py   # con OpenRouter
```

Los tests usan `GenericFakeChatModel`, un modelo falso de LangChain que devuelve respuestas
predefinidas. Fíjate en cómo están escritos: es la técnica que usarás para testear agentes.

## Retos opcionales (para subir nota)

- Prueba el chat con los dos perfiles. ¿`/tokens` funciona igual en ambos? Si no, ¿por qué?
  (Pista: relee la advertencia sobre `usage_metadata` en streaming.)

- Permite cambiar el system prompt con `/system <texto>` (¿qué pasa con el historial?).
- Muestra cuántos tokens de **entrada** costó cada turno y observa cómo crecen. Relaciónalo
  con la pregunta 2 de autoevaluación.
- Guarda la conversación en un JSON al salir y cárgala al arrancar
  (pista: `langchain.messages` tiene utilidades para convertir mensajes a/desde diccionarios;
  búscalas en la documentación).

Cuando termines: *"revisa el ejercicio del capítulo 1"*. Incluye tus respuestas a la
autoevaluación si quieres que también las comentemos.
