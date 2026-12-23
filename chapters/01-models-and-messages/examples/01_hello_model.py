"""Ejemplo 1: crear un modelo con init_chat_model e inspeccionar la respuesta.

Aquí creamos el modelo "a mano" para que veas qué hace init_chat_model con cada perfil.
En el resto del libro usaremos book.create_model(), que hace exactamente esto.
"""

import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()
profile = os.getenv("PROFILE", "lmstudio")

if profile == "lmstudio":
    # LM Studio imita la API de OpenAI -> integración "openai" apuntando a tu Mac.
    model = init_chat_model(
        os.environ["LMSTUDIO_MODEL"],
        model_provider="openai",
        base_url=os.getenv("LMSTUDIO_BASE_URL", "http://localhost:1234/v1"),
        api_key="lm-studio",  # LM Studio no valida la clave, pero el cliente exige una
        temperature=0.7,
        max_tokens=1000,
    )
else:
    # OpenRouter tiene integración propia (langchain-openrouter); lee OPENROUTER_API_KEY.
    model = init_chat_model(
        "openrouter:" + os.environ["OPENROUTER_MODEL"],
        temperature=0.7,
        max_tokens=1000,
    )

print("Clase creada por init_chat_model:", type(model).__name__)

response = model.invoke("Explica en dos frases qué es LangChain.")

print("Tipo de respuesta:", type(response).__name__)
print("\n--- .text ---")
print(response.text)
print("\n--- .content_blocks (tipos de bloque) ---")
print([block["type"] for block in response.content_blocks])
print("\n--- .usage_metadata ---")
print(response.usage_metadata)
print("\n--- .response_metadata (modelo y motivo de parada) ---")
meta = response.response_metadata
print(meta.get("model_name") or meta.get("model"), "|", meta.get("finish_reason") or meta.get("stop_reason"))
