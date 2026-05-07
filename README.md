# ChatBot Hospital El Pino - Fase 2

Asistente de gestión y clasificación de camas del Hospital El Pino, utilizando LLM local con arquitectura RAG.

## Requisitos

- Python 3.10+
- Node.js 18+
- Ollama instalado y ejecutándose

## Estructura del Proyecto

```
ChatBoot/
├── backend/
│   ├── src/
│   │   ├── data_loader.py    # Carga y procesa datasets
│   │   ├── llm_setup.py      # Configuración RAG + LLM
│   │   └── main.py           # API FastAPI
│   ├── data/                 # ChromaDB (se crea automáticamente)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── layouts/
│   │   └── pages/
│   ├── astro.config.mjs
│   └── package.json
└── *.xlsx, *.csv             # Datasets clínicos
```

## Instalación y Ejecución

### 1. Ollama (LLM Local)

```bash
# Instalar Ollama (Windows/Mac/Linux)
# Descargar desde: https://ollama.com

# Descargar modelo Llama 3.2
ollama pull llama3.2:latest

# Iniciar servicio
ollama serve
```

### 2. Backend (Python + FastAPI)

```bash
# Crear entorno virtual (opcional)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Instalar dependencias
cd backend
pip install -r requirements.txt

# Ejecutar una vez para crear la base de datos vectorial
python -c "from src.data_loader import initialize_database; initialize_database()"

# Iniciar API
python -m src.main
# La API estará en http://localhost:8000
```

### 3. Frontend (Astro + Tailwind)

```bash
cd frontend
npm install
npm run dev
# El frontend estará en http://localhost:4321
```

## Endpoints de la API

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/` | GET | Estado de la API |
| `/health` | GET | Verificación de salud |
| `/chat` | POST | Enviar mensaje al chatbot |
| `/context/{query}` | GET | Ver contexto recuperado |

## Ejemplo de Uso

```bash
# Consultar la API
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Paciente de 45 años, diagnóstico J69.0"}'
```

## Preguntas de Prueba (Validación)

1. ¿Qué probabilidad hay de que un paciente con código E11.9 requiera cama quirúrgica?
2. Clasifica el código J69.0 como médico o quirúrgico
3. ¿Qué recursos clínicos requiere un paciente GRD 041013?
4. Paciente hombre de 60 años, código principal I10 - ¿qué tipo de cama necesita?
5. ¿Cuál es el precio FONASA del GRD 11011?
6. Si falta la edad, el sistema debe pedirla como pregunta de validación
7. Paciente mujer de 30 años, código K35.9 - classify y da probabilidad
8. ¿Qué GRD corresponde a septicemia con complicaciones?
9. Paciente de 70 años, códigos J44.0 y I48.0 - ¿cuál es la clasificación?
10. Da la probabilidad de requerir pabellón para procedimientos vasculares intracranial

## Tecnologías Utilizadas

- **Backend**: FastAPI, LangChain, ChromaDB, Ollama (Llama 3.2)
- **Frontend**: Astro, Tailwind CSS
- **Datos**: ICD-10, ICD-9, IR-GRD V3.1, Registros Clínicos El Pino