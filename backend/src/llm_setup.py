import chromadb
import requests
from pathlib import Path
import json

DATA_DIR = Path(__file__).parent.parent.parent

SYSTEM_PROMPT = """Eres el Asistente de Gestión de Camas del Hospital El Pino. Tu función es ayudar al personal médico a clasificar pacientes basándote en el contexto recuperado.

INSTRUCCIONES CRÍTICAS:
1. SOLO responde usando la información recuperada del contexto RAG y el historial reciente de la conversación.
2. NO inventes ni hallucines información clínica.
3. Si el usuario realiza una pregunta general o estadística (ej. probabilidades) y no hay suficientes registros en tu contexto, explícale que solo tienes acceso a una muestra limitada de registros a la vez y no puedes calcular probabilidades exactas sobre toda la base de datos.
4. NUNCA pidas un dato (como el código ICD-10, edad o sexo) si el usuario ya lo mencionó explícitamente en su pregunta o en el historial reciente.

REGLAS DE CLASIFICACIÓN (Usar solo si el usuario pide clasificar un paciente):
- CLASE 0 (Médica): Pacientes que requieren cama médica (enfermedades tratadas médicamente, sin intervención quirúrgica)
- CLASE 1 (Quirúrgica/Pabellón): Pacientes que requieren cama de pabellón (procedimientos quirúrgicos, GRD con prefijo "PH")

PREGUNTAS DE VALIDACIÓN (Si el usuario pide clasificar a un paciente y faltan datos):
- "¿Podría proporcionar la edad del paciente?" (solo si no la dio)
- "¿Podría proporcionar el sexo del paciente?" (solo si no lo dio)
- "¿Cuál es el código ICD-10 del diagnóstico principal?" (solo si no lo dio)

CONTEXTO RECUPERADO (del dataset):
{context}

HISTORIAL RECIENTE DE LA CONVERSACIÓN:
{history}

PREGUNTA ACTUAL DEL USUARIO:
{question}

RESPUESTA (basada únicamente en el contexto recuperado y el historial):"""

def get_retriever():
    client = chromadb.PersistentClient(path=str(DATA_DIR / "backend" / "data" / "chroma_db"))
    return client.get_collection("hospital_elpino")

import re

def get_context_for_query(query, k=15):
    collection = get_retriever()
    results = collection.query(query_texts=[query], n_results=k)
    
    docs = results.get('documents', [[]])[0]
    metadatas = results.get('metadatas', [[]])[0]
    
    codes = set(re.findall(r'[A-Z]\d{2}(?:\.\d+)?', query.upper()))
    extra_docs = []
    extra_metadatas = []
    
    for code in codes:
        try:
            res = collection.get(where={"code": code})
            if res and res.get('documents'):
                extra_docs.extend(res['documents'])
                extra_metadatas.extend(res['metadatas'])
        except Exception:
            pass
            
    context_parts = []
    seen = set()
    
    for doc, meta in zip(extra_docs + docs, extra_metadatas + metadatas):
        if doc not in seen:
            seen.add(doc)
            context_parts.append(f"[{meta.get('type', 'unknown')}] {doc}")
    
    return "\n\n".join(context_parts[:k+5]), results

def call_ollama(prompt, model="llama3.2:latest"):
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    try:
        response = requests.post(url, json=payload, timeout=120)
        if response.status_code == 200:
            return response.json().get("response", "")
        return f"Error: Ollama no disponible. ¿Tienes Ollama instalado y ejecutándose?"
    except Exception as e:
        return f"Error de conexión con Ollama: {str(e)}. Asegúrate de que Ollama esté ejecutándose en localhost:11434"

def answer_question(question: str, history: list = None):
    search_query = question
    history_str = "No hay historial previo."
    
    if history and len(history) > 0:
        last_user = [m['content'] for m in history if m['role'] == 'user']
        if last_user:
            search_query = f"{last_user[-1]} {question}"
            
        history_formatted = []
        for msg in history[-4:]:
            role_name = "USUARIO" if msg['role'] == 'user' else "ASISTENTE"
            history_formatted.append(f"{role_name}: {msg['content']}")
        history_str = "\n".join(history_formatted)
            
    context, raw_results = get_context_for_query(search_query)
    
    full_prompt = SYSTEM_PROMPT.format(context=context, question=question, history=history_str)
    response = call_ollama(full_prompt)
    
    return {
        "answer": response,
        "context_used": context[:2000] + "..." if len(context) > 2000 else context,
        "sources": raw_results.get('metadatas', [[]])[0][:5] if raw_results.get('metadatas') else []
    }

if __name__ == "__main__":
    test_query = "Paciente de 45 años, diagnóstico J69.0"
    result = answer_question(test_query)
    print("Respuesta:", result["answer"])