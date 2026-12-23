"""Ejemplo 3: stream token a token y suma de chunks."""

from book import create_model

model = create_model()  # perfil de .env (ver src/book/models.py)

full = None  # acumulará la suma de todos los AIMessageChunk
for chunk in model.stream("Escribe un haiku sobre el código limpio."):
    print(chunk.text, end="", flush=True)
    full = chunk if full is None else full + chunk

print("\n\nTipo del acumulado:", type(full).__name__)
print("Texto completo igual al impreso:", full.text.strip()[:40], "...")
print("Tokens (pueden ser None según el proveedor):", full.usage_metadata)
