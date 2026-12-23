"""Tests del ejercicio 1. Usan modelos falsos: no hacen llamadas reales ni gastan tokens."""

import pytest
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel

from chat import TokenCounter, create_history, reset_history, send


def fake_model(*replies: str) -> GenericFakeChatModel:
    return GenericFakeChatModel(messages=iter([AIMessage(r) for r in replies]))


class Spy:
    """Envuelve un modelo y guarda una copia de los mensajes que recibe en cada llamada."""

    def __init__(self, model):
        self.model = model
        self.calls: list[list] = []

    def stream(self, messages, *args, **kwargs):
        self.calls.append(list(messages))
        return self.model.stream(messages, *args, **kwargs)

    def invoke(self, *args, **kwargs):
        pytest.fail("send() debe usar stream(), no invoke()")


class BrokenModel:
    def stream(self, *args, **kwargs):
        raise ConnectionError("sin red")

    invoke = stream


# --- create_history ----------------------------------------------------------

def test_history_starts_with_system_message():
    history = create_history("Sé breve.")
    assert len(history) == 1
    assert isinstance(history[0], SystemMessage)
    assert history[0].text == "Sé breve."


# --- send --------------------------------------------------------------------

def test_send_returns_reply_and_updates_history():
    history = create_history()
    reply = send(fake_model("Hola Ana"), history, "Hola, soy Ana")

    assert isinstance(reply, AIMessage)
    assert reply.text == "Hola Ana"
    assert [type(m) for m in history][1:] == [HumanMessage, type(reply)]
    assert history[1].text == "Hola, soy Ana"
    assert history[2] is reply


def test_send_calls_on_token_for_each_chunk():
    tokens: list[str] = []
    send(fake_model("uno dos tres"), create_history(), "cuenta", on_token=tokens.append)

    assert len(tokens) > 1, "debería llegar en varios chunks (¿usaste stream?)"
    assert "".join(tokens) == "uno dos tres"


def test_send_passes_full_history_to_model():
    spy = Spy(fake_model("Hola Ana", "Te llamas Ana"))
    history = create_history()

    send(spy, history, "Me llamo Ana")
    send(spy, history, "¿Cómo me llamo?")

    second_call = spy.calls[1]
    assert [m.text for m in second_call[1:]] == ["Me llamo Ana", "Hola Ana", "¿Cómo me llamo?"]
    assert isinstance(second_call[0], SystemMessage)


def test_send_leaves_history_intact_on_error():
    history = create_history()
    send(fake_model("ok"), history, "primero")
    before = list(history)

    with pytest.raises(ConnectionError):
        send(BrokenModel(), history, "esto falla")

    assert history == before


# --- reset_history -----------------------------------------------------------

def test_reset_keeps_only_system_message_in_same_list():
    history = create_history("Reglas")
    send(fake_model("a"), history, "x")
    same_list = history

    reset_history(history)

    assert history is same_list
    assert len(history) == 1 and history[0].text == "Reglas"


# --- TokenCounter ------------------------------------------------------------

def test_counter_accumulates_tokens():
    counter = TokenCounter()
    usage = {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}
    counter.record(AIMessage("a", usage_metadata=usage))
    counter.record(AIMessage("b", usage_metadata=usage))

    assert (counter.input_tokens, counter.output_tokens, counter.total_tokens) == (20, 10, 30)


def test_counter_tolerates_missing_usage():
    counter = TokenCounter()
    counter.record(AIMessage("sin datos de uso"))
    assert (counter.input_tokens, counter.output_tokens, counter.total_tokens) == (0, 0, 0)
