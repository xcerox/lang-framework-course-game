"""Ejercicio 1: chat de terminal con historial gestionado a mano.

Ejecuta:  uv run chapters/01-models-and-messages/exercise/chat.py
Tests:    uv run pytest chapters/01-models-and-messages/exercise -v
"""

from __future__ import annotations

from collections.abc import Callable

from langchain.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage

from book import create_model, model_description

SYSTEM_PROMPT = "Eres un asistente amable y conciso. Respondes en español."


def create_history(system_prompt: str = SYSTEM_PROMPT) -> list[AnyMessage]:
    """Devuelve un historial nuevo que empieza con el SystemMessage."""
    # TODO
    raise NotImplementedError


def send(
    model,
    history: list[AnyMessage],
    text: str,
    on_token: Callable[[str], None] | None = None,
) -> AIMessage:
    """Añade el mensaje del usuario, hace streaming de la respuesta y la guarda en el historial.

    Si el modelo falla, el historial queda como estaba y la excepción se propaga.
    """
    # TODO
    raise NotImplementedError


def reset_history(history: list[AnyMessage]) -> None:
    """Deja en el historial solo el SystemMessage inicial (modifica la lista en sitio)."""
    # TODO
    raise NotImplementedError


class TokenCounter:
    """Acumula los tokens consumidos a lo largo de la conversación."""

    def __init__(self) -> None:
        self.input_tokens = 0
        self.output_tokens = 0
        self.total_tokens = 0

    def record(self, message: AIMessage) -> None:
        """Suma el usage_metadata del mensaje (que puede ser None)."""
        # TODO
        raise NotImplementedError


def main() -> None:
    model = create_model()  # LM Studio u OpenRouter según PROFILE en .env
    history = create_history()
    counter = TokenCounter()

    print(f"Chat listo ({model_description()}). Comandos: /tokens /history /reset /quit")
    # TODO: bucle de lectura con input("tú> "), comandos y llamada a send(...)
    #       imprimiendo en vivo con on_token. Maneja errores y Ctrl+C.


if __name__ == "__main__":
    main()
