"""Ejemplo 2: mensajes con roles, formato diccionario y la 'falta de memoria' del modelo."""

from langchain.messages import AIMessage, HumanMessage, SystemMessage

from book import create_model

model = create_model(temperature=0)  # perfil de .env (ver src/book/models.py)

# 1) Few-shot: un AIMessage "fabricado" enseña el formato de respuesta.
conversation = [
    SystemMessage("Eres un traductor de español a inglés. Responde solo con la traducción."),
    HumanMessage("Me encanta programar."),
    AIMessage("I love programming."),
    HumanMessage("Me encanta construir aplicaciones."),
]
print("Traducción:", model.invoke(conversation).text)

# 2) El mismo tipo de conversación, en formato diccionario.
conversation_dict = [
    {"role": "system", "content": "Respondes siempre en una sola línea."},
    {"role": "user", "content": "Dame un nombre para un gato naranja."},
]
print("Formato dict:", model.invoke(conversation_dict).text)

# 3) El modelo NO tiene memoria entre llamadas.
model.invoke("Me llamo Ana. Recuérdalo.")
without_history = model.invoke("¿Cómo me llamo?")
print("\nSin historial:", without_history.text)

history = [HumanMessage("Me llamo Ana. Recuérdalo.")]
history.append(model.invoke(history))  # guardamos la respuesta en el historial
history.append(HumanMessage("¿Cómo me llamo?"))
print("Con historial:", model.invoke(history).text)
