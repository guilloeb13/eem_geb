# EEM-IA: Sistema de Estudios de Estado Mayor con IA

Sistema automatizado para la elaboración de **Estudios de Estado Mayor (E.E.M.)** conforme al *Manual de Estudio de Estado Mayor – Curso Avanzado (AGA)*. Integra inteligencia artificial local (Ollama) para asistir en cada fase doctrinaria del estudio.

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Arquitectura](#-arquitectura)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Configuración](#-configuración)
- [Uso](#-uso)
- [API Reference](#-api-reference)
- [Ejemplos](#-ejemplos)
- [Testing](#-testing)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Doctrina del E.E.M.](#-doctrina-del-eem)
- [Licencia](#-licencia)

---

## ✨ Características

### Funcionalidades Principales

- **Asistente Doctrinario Completo**: Guía paso a paso en las 5 fases obligatorias del E.E.M.
  - A. PROBLEMA
  - B. FACTORES RELACIONADOS CON EL PROBLEMA
  - C. DISCUSIÓN (Soluciones, Análisis AFA, Consideraciones)
  - D. CONCLUSIÓN
  - E. ACCIONES RECOMENDADAS

- **Integración con IA Local (Ollama)**:
  - Identificación y refinamiento del Problema
  - Sugerencia de Criterios, Hechos, Hipótesis y Definiciones
  - Generación de Posibles Soluciones
  - Análisis AFA (Adecuabilidad, Factibilidad, Aceptabilidad)
  - Redacción de Conclusión y Acciones Recomendadas

- **Validación Doctrinaria Automática**:
  - Verificación de verbos en infinitivo
  - Cumplimiento de estructura obligatoria
  - Reglas de Claridad, Concisión y Precisión

- **Generación de Documentos**:
  - Exportación en Markdown, HTML y JSON
  - Plantilla doctrinaria oficial
  - Inclusión de anexos y referencias

- **API RESTful Completa**:
  - Endpoints para cada fase del estudio
  - Persistencia en base de datos (SQLite/PostgreSQL)
  - Gestión de workflow y progreso

---

## 🏗 Arquitectura

```
eem_ia/
├── core/               # Modelos Pydantic y lógica de workflow
│   ├── models.py       # Dataclasses de todos los elementos del EEM
│   ├── workflow.py     # Máquina de estados del estudio
│   └── validation.py   # Validaciones doctrinarias
├── doctrinal/          # Lógica de negocio doctrinaria
│   ├── problem_logic.py       # Construcción del Problema
│   ├── factors_logic.py       # Gestión de Factores
│   ├── discussion_logic.py    # Soluciones y Análisis AFA
│   ├── conclusion_logic.py    # Redacción de Conclusión
│   └── actions_logic.py       # Generación de Acciones
├── ai/                 # Integración con IA
│   ├── llm_client.py   # Cliente Ollama
│   └── prompts.py      # Prompts doctrinarios
├── api/                # API FastAPI
│   ├── main.py         # Aplicación principal
│   ├── schemas.py      # Esquemas de entrada/salida
│   └── routes_eem.py   # Endpoints REST
├── db/                 # Base de datos
│   ├── database.py     # Configuración SQLAlchemy
│   └── entities.py     # Tablas y entidades
├── templates/          # Plantillas de documentos
│   └── eem_document.md.j2
├── tests/              # Tests unitarios
└── infra/              # Infraestructura
    ├── Dockerfile
    ├── docker-compose.yml
    └── requirements.txt
```

---

## 📦 Requisitos

### Software

- **Python 3.11+**
- **Docker** y **Docker Compose** (para despliegue)
- **Ollama** (para IA local)

### Hardware Recomendado para IA

- CPU: 4+ cores
- RAM: 8GB+ (16GB recomendado)
- GPU: Opcional, pero mejora rendimiento (NVIDIA con CUDA)

---

## 🚀 Instalación

### Opción 1: Instalación Local

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-org/eem_ia.git
cd eem_ia

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r infra/requirements.txt

# 4. Instalar Ollama
# Visita https://ollama.ai y sigue las instrucciones para tu SO

# 5. Descargar modelo de IA (ejemplo: llama2)
ollama pull llama2

# 6. Iniciar Ollama
ollama serve  # Se ejecuta en http://localhost:11434
```

### Opción 2: Docker (Recomendado)

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-org/eem_ia.git
cd eem_ia

# 2. Construir y levantar contenedores
cd infra
docker-compose up -d

# 3. Descargar modelo en el contenedor Ollama
docker exec -it eem-ia-ollama ollama pull llama2

# 4. Verificar que todo esté corriendo
docker-compose ps
```

---

## ⚙ Configuración

### Variables de Entorno

Crear archivo `.env` en la raíz del proyecto:

```env
# Base de datos
DATABASE_URL=sqlite:///./eem_ia.db
# Para PostgreSQL: DATABASE_URL=postgresql://user:password@localhost:5432/eem_ia

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# API
API_HOST=0.0.0.0
API_PORT=8000
```

---

## 💻 Uso

### Iniciar el Servidor

#### Local

```bash
cd eem_ia
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

#### Docker

```bash
docker-compose up -d
```

### Acceder a la Documentación

Una vez iniciado, accede a:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

---

## 📚 API Reference

### Endpoints Principales

#### 1. Gestión de Estudios

```http
POST /eem/estudios
GET  /eem/estudios/{id}
```

#### 2. Problema (Párrafo A)

```http
POST /eem/estudios/{id}/problema
```

**Request Body:**

```json
{
  "efectos_adversos": "La planificación es ineficiente",
  "causas": "Falta de herramientas digitales",
  "tarea_que": "Desarrollar",
  "tarea_ambito": "un sistema de planificación",
  "tarea_cuando": "antes del 31 de diciembre de 2025",
  "proposito": "mejorar la eficiencia operacional",
  "usar_asistente_ia": true
}
```

#### 3. Factores (Párrafo B)

```http
POST /eem/estudios/{id}/factores
```

#### 4. Soluciones (Párrafo C)

```http
POST /eem/estudios/{id}/soluciones/generar
```

#### 5. Análisis AFA

```http
POST /eem/estudios/{id}/analisis/afa
```

#### 6. Documento Final

```http
GET /eem/estudios/{id}/documento?formato=markdown
```

---

## 🎯 Ejemplos

### Ejemplo Completo: Crear un Estudio E.E.M.

```python
import requests

BASE_URL = "http://localhost:8000/eem"

# 1. Crear estudio
estudio = requests.post(f"{BASE_URL}/estudios", json={
    "organizacion": "COMANDO DE EDUCACIÓN Y DOCTRINA",
    "lugar": "Buenos Aires",
    "numero_estudio": "001/2025",
    "calificacion": "RESERVADO",
    "directriz_comandante": "Mejorar el proceso de planificación operacional",
    "situacion_inicial": "Actualmente la planificación es manual y lenta",
    "autor": "Estado Mayor"
}).json()

estudio_id = estudio["id"]
print(f"✓ Estudio creado: {estudio_id}")

# 2. Definir Problema (con asistente IA)
problema = requests.post(f"{BASE_URL}/estudios/{estudio_id}/problema", json={
    "usar_asistente_ia": true  # IA analizará la situación inicial
}).json()

print(f"✓ Problema: {problema['enunciado_problema']}")

# 3. Agregar Factores
factores = requests.post(f"{BASE_URL}/estudios/{estudio_id}/factores", json={
    "criterios_criticos": [
        {
            "texto": "La solución debe estar operativa antes del 31/12/2025",
            "es_critico": true
        }
    ],
    "hechos": [
        {
            "texto": "Se cuenta con presupuesto asignado para el proyecto",
            "verificado": true
        }
    ],
    "usar_asistente_ia": true
}).json()

print(f"✓ Factores agregados")

# 4. Generar Soluciones (con IA)
soluciones = requests.post(
    f"{BASE_URL}/estudios/{estudio_id}/soluciones/generar",
    json={"num_soluciones": 3, "usar_asistente_ia": true}
).json()

print(f"✓ {len(soluciones)} soluciones generadas")

# 5. Realizar Análisis AFA
analisis_afa = requests.post(
    f"{BASE_URL}/estudios/{estudio_id}/analisis/afa",
    json={"usar_asistente_ia": true}
).json()

print(f"✓ Análisis AFA completado")

# 6. Obtener Documento Final
documento = requests.get(
    f"{BASE_URL}/estudios/{estudio_id}/documento",
    params={"formato": "markdown"}
).json()

print(f"✓ Documento generado")
print(documento["contenido"])
```

### Ejemplo de Resultado: Documento E.E.M.

```markdown
COMANDO DE EDUCACIÓN Y DOCTRINA
BUENOS AIRES
2025-11-27

**ESTUDIO DE ESTADO MAYOR No 001/2025**

**CALIFICACIÓN:** RESERVADO

---

## A. PROBLEMA

### Enunciado del Problema

**Desarrollar un sistema de gestión de planificación operacional en el Comando de Operaciones antes del 31 de diciembre de 2025, a fin de mejorar la eficiencia y rapidez de la planificación.**

---

## B. FACTORES RELACIONADOS CON EL PROBLEMA

### 1. Criterios

#### a. Criterios Críticos

1. La solución debe estar operativa antes del 31/12/2025

...

## C. DISCUSIÓN

### 1. Posibles Soluciones

#### Solución 1

Desarrollar internamente un sistema de gestión de planificación operacional...

#### Análisis AFA - Solución 1

**Adecuabilidad: ADECUADA**
- Afinidad: ✓
- Integridad: ✓
- Ámbito: ✓
- Oportunidad: ✓

...

## D. CONCLUSIÓN

Desarrollar internamente un sistema de gestión de planificación operacional...

## E. ACCIONES RECOMENDADAS

1. **Comandante:** Aprobar la solución propuesta
2. **Jefatura de Operaciones:** Emitir directiva de implementación
...
```

---

## 🧪 Testing

### Ejecutar Tests

```bash
# Todos los tests
pytest tests/ -v

# Tests específicos
pytest tests/test_problem_logic.py -v

# Con cobertura
pytest tests/ --cov=. --cov-report=html
```

### Tests Disponibles

- `test_problem_logic.py`: Validación del Problema
- `test_discussion_logic.py`: Análisis AFA y Soluciones
- `test_end_to_end.py`: Flujo completo de un estudio

---

## 📁 Estructura del Proyecto

```
eem_ia/
├── core/               # Núcleo del sistema
├── doctrinal/          # Lógica doctrinaria del E.E.M.
├── ai/                 # Integración con IA
├── api/                # API REST FastAPI
├── db/                 # Base de datos
├── templates/          # Plantillas de documentos
├── tests/              # Tests unitarios
└── infra/              # Docker, requirements
```

---

## 📖 Doctrina del E.E.M.

### Fórmula del Problema

```
PROBLEMA = TAREA, a fin de PROPÓSITO

donde:
  TAREA = QUÉ + DÓNDE/QUIÉN + CUÁNDO
  PROPÓSITO = PARA QUÉ
```

### Proceso de Identificación

1. **¿Qué está errado?** → Efectos Adversos
2. **¿Por qué está errado?** → Causas
3. **¿Qué/dónde/cuándo hacer?** → Tarea
4. **¿Para qué?** → Propósito

### Análisis AFA

**Adecuabilidad:**
- Afinidad: ¿solución y tarea misma naturaleza?
- Integridad: ¿cuánto del QUÉ atiende?
- Ámbito: ¿cuánto del DÓNDE atiende?
- Oportunidad: ¿cumple el CUÁNDO?

**Factibilidad:**
- Disponibilidad: recursos suficientes
- Calidad: capacidades técnicas/humanas
- Ambiente: condiciones físicas adecuadas

**Aceptabilidad:**
- Costo-Beneficio-Riesgo
- Efectos con éxito / sin éxito

---

## 🔧 Desarrollo

### Agregar Nueva Funcionalidad

1. **Modelo**: Agregar en `core/models.py`
2. **Lógica**: Crear en `doctrinal/`
3. **Entidad DB**: Agregar en `db/entities.py`
4. **Endpoint**: Crear en `api/routes_eem.py`
5. **Test**: Crear en `tests/`

### Convenciones de Código

- **PEP 8** para estilo de código Python
- **Docstrings** en todas las funciones públicas
- **Type hints** obligatorios
- **Tests** para toda nueva funcionalidad

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork del repositorio
2. Crear branch para feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit de cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push al branch (`git push origin feature/nueva-funcionalidad`)
5. Abrir Pull Request

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 📞 Soporte

Para preguntas, issues o sugerencias:

- **Issues**: https://github.com/tu-org/eem_ia/issues
- **Documentación**: http://localhost:8000/docs
- **Email**: soporte@eem-ia.mil

---

**EEM-IA v1.0.0** - Sistema de Estudios de Estado Mayor con IA

*Desarrollado conforme al Manual de Estudio de Estado Mayor – Curso Avanzado (AGA)*
