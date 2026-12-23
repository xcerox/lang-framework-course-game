"""Ejemplo 4: batch en paralelo (ordenado) y batch_as_completed (por orden de llegada)."""

import time

from book import create_model

# max_tokens alto: los modelos con razonamiento gastan tokens "pensando" antes de responder.
model = create_model(max_tokens=1000)  # perfil de .env (ver src/book/models.py)

questions = [
    "Capital de Francia. Solo el nombre.",
    "Capital de Japón. Solo el nombre.",
    "Capital de Perú. Solo el nombre.",
]

start = time.perf_counter()
# Con LM Studio las peticiones pueden encolarse (un solo modelo en tu Mac);
# con OpenRouter gratis, más concurrencia = más riesgo de error 429 (límite por minuto).
answers = model.batch(questions, config={"max_concurrency": 3})
print(f"batch tardó {time.perf_counter() - start:.1f}s")
for question, answer in zip(questions, answers):
    print(f"  {question[:20]:<22} -> {answer.text}")

print("\nbatch_as_completed (índice original, respuesta):")
for index, answer in model.batch_as_completed(questions):
    print(f"  #{index} -> {answer.text}")
