"""Diagnóstico de conexión: comprueba que tu modelo hace todo lo que el libro necesita.

Uso:
    uv run check-connection              # perfil de PROFILE en .env
    uv run check-connection openrouter   # un perfil concreto
    uv run check-connection all          # ambos
"""

from __future__ import annotations

import os
import sys
import time
from collections.abc import Callable

import httpx
from langchain.tools import tool
from pydantic import BaseModel, Field

from book.models import (
    DEFAULT_LMSTUDIO_BASE_URL,
    PROFILES,
    active_profile,
    create_model,
    model_description,
    model_name,
)

OK, FAIL, WARN = "✅", "❌", "⚠️ "


class City(BaseModel):
    """Datos básicos de una ciudad."""

    name: str = Field(description="Nombre de la ciudad")
    country: str = Field(description="País al que pertenece")


@tool
def add(a: int, b: int) -> int:
    """Suma dos números enteros."""
    return a + b


def _step(name: str, fn: Callable[[], str]) -> bool:
    start = time.perf_counter()
    try:
        detail = fn()
    except Exception as e:  # noqa: BLE001 - queremos mostrar cualquier fallo
        print(f"  {FAIL} {name}: {type(e).__name__}: {str(e)[:200]}")
        return False
    print(f"  {OK} {name} ({time.perf_counter() - start:.1f}s) {detail}")
    return True


def _lmstudio_server() -> str:
    base_url = os.getenv("LMSTUDIO_BASE_URL", DEFAULT_LMSTUDIO_BASE_URL)
    try:
        r = httpx.get(f"{base_url}/models", timeout=5)
        r.raise_for_status()
    except httpx.HTTPError as e:
        raise ConnectionError(
            f"No responde {base_url}. Abre LM Studio y arranca el servidor (`lms server start`)."
        ) from e
    available = [m["id"] for m in r.json().get("data", [])]
    wanted = model_name("lmstudio")
    if wanted not in available:
        raise LookupError(
            f"'{wanted}' no está en LM Studio. Disponibles: {', '.join(available) or 'ninguno'}"
            ". Ajusta LMSTUDIO_MODEL en .env o descarga el modelo."
        )
    return f"→ {len(available)} modelo(s) disponibles"


def _openrouter_account() -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Falta OPENROUTER_API_KEY en .env (https://openrouter.ai/keys)")
    r = httpx.get(
        "https://openrouter.ai/api/v1/key",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=10,
    )
    r.raise_for_status()
    data = r.json().get("data", {})
    free_requests = data.get("free_model_daily_requests")
    return f"→ peticiones gratis hoy: {free_requests}" if free_requests else "→ clave válida"


def check(profile: str) -> bool:
    print(f"\n=== {model_description(profile)} ===")
    precheck = _lmstudio_server if profile == "lmstudio" else _openrouter_account
    if not _step("servidor / cuenta", precheck):
        return False

    model = create_model(profile, temperature=0, max_tokens=2000, timeout=120)

    def invoke() -> str:
        r = model.invoke("Responde únicamente con la palabra: OK")
        return f"→ {r.text.strip()[:40]!r} · tokens: {r.usage_metadata}"

    def stream() -> str:
        chunks = [c.text for c in model.stream("Cuenta del 1 al 5 separado por comas.")]
        return f"→ {len(chunks)} chunks: {''.join(chunks).strip()[:40]!r}"

    def tools() -> str:
        r = model.bind_tools([add]).invoke("¿Cuánto es 1234 + 4321? Usa la herramienta.")
        if not r.tool_calls:
            raise AssertionError(f"el modelo no llamó a la herramienta; respondió {r.text[:80]!r}")
        call = r.tool_calls[0]
        return f"→ {call['name']}({call['args']})"

    def structured() -> str:
        r = model.with_structured_output(City).invoke("¿Cuál es la capital de Japón?")
        if not isinstance(r, City):
            raise AssertionError(f"se esperaba City y llegó {r!r}")
        return f"→ {r!r}"

    results = [
        _step("invoke", invoke),
        _step("stream", stream),
        _step("herramientas (cap. 2)", tools),
        _step("salida estructurada (cap. 3)", structured),
    ]
    return all(results)


def main() -> None:
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else None
    profiles = list(PROFILES) if arg == "all" else [active_profile(arg)]
    summary = {p: check(p) for p in profiles}

    print("\n=== Resumen ===")
    for p, ok in summary.items():
        print(f"  {OK if ok else FAIL} {p}")
    if not all(summary.values()):
        print(
            f"\n{WARN}Si falla 'herramientas' o 'salida estructurada' con un modelo local, "
            "prueba otro modelo con soporte de tool use (icono del martillo en LM Studio)."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
