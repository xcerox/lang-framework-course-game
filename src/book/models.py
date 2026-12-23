"""Crea el chat model del libro según el perfil elegido en .env (variable PROFILE).

Perfiles:
- ``lmstudio``: un modelo local servido por LM Studio. Su API es compatible con la de
  OpenAI, así que usamos la integración ``openai`` apuntando a ``base_url``.
- ``openrouter``: modelos remotos (los ``:free`` no cuestan nada) con la integración
  dedicada ``langchain-openrouter``.

No hay magia: es ``init_chat_model`` con los argumentos de cada perfil. Así el resto del
código del libro no sabe ni le importa dónde corre el modelo.
"""

from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel

load_dotenv()  # busca .env subiendo desde el directorio actual

PROFILES = ("lmstudio", "openrouter")

DEFAULT_LMSTUDIO_BASE_URL = "http://localhost:1234/v1"
DEFAULT_LMSTUDIO_MODEL = "google/gemma-4-12b"
DEFAULT_OPENROUTER_MODEL = "z-ai/glm-5.3:free"


def active_profile(profile: str | None = None) -> str:
    """Devuelve el perfil pedido o, si no se indica, el de la variable PROFILE."""
    profile = (profile or os.getenv("PROFILE", "lmstudio")).strip().lower()
    if profile not in PROFILES:
        raise ValueError(f"PROFILE={profile!r} no es válido. Usa uno de: {', '.join(PROFILES)}")
    return profile


def model_name(profile: str | None = None) -> str:
    """Nombre del modelo configurado para el perfil."""
    if active_profile(profile) == "lmstudio":
        return os.getenv("LMSTUDIO_MODEL", DEFAULT_LMSTUDIO_MODEL)
    return os.getenv("OPENROUTER_MODEL", DEFAULT_OPENROUTER_MODEL)


def model_description(profile: str | None = None) -> str:
    """Texto corto para mostrar al usuario, p. ej. 'lmstudio · google/gemma-4-12b'."""
    return f"{active_profile(profile)} · {model_name(profile)}"


def create_model(profile: str | None = None, **kwargs: Any) -> BaseChatModel:
    """Crea el chat model del perfil activo.

    Los ``kwargs`` (temperature, max_tokens, timeout, max_retries...) se pasan tal cual a
    ``init_chat_model``.
    """
    profile = active_profile(profile)
    name = model_name(profile)

    if profile == "lmstudio":
        return init_chat_model(
            name,
            model_provider="openai",
            base_url=os.getenv("LMSTUDIO_BASE_URL", DEFAULT_LMSTUDIO_BASE_URL),
            api_key=os.getenv("LMSTUDIO_API_KEY", "lm-studio"),  # LM Studio no la exige
            **kwargs,
        )

    if not os.getenv("OPENROUTER_API_KEY"):
        raise RuntimeError(
            "Falta OPENROUTER_API_KEY en .env. Créala gratis en https://openrouter.ai/keys"
        )
    # Los modelos gratuitos tienen límites por minuto: más reintentos ayudan.
    kwargs.setdefault("max_retries", 4)
    return init_chat_model(name, model_provider="openrouter", **kwargs)
