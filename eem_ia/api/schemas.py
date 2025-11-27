"""
Esquemas Pydantic para la API REST.
Define los modelos de entrada/salida para los endpoints.
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


# ============================================================================
# ESQUEMAS BASE
# ============================================================================

class HealthResponse(BaseModel):
    """Respuesta del endpoint de health check"""
    status: str
    timestamp: datetime
    ollama_available: bool
    database_connected: bool


# ============================================================================
# ESQUEMAS PARA ESTUDIO EEM
# ============================================================================

class EstudioCreateRequest(BaseModel):
    """Request para crear un nuevo estudio"""
    organizacion: str
    lugar: str
    numero_estudio: str
    calificacion: Optional[str] = "RESERVADO"
    directriz_comandante: Optional[str] = None
    situacion_inicial: Optional[str] = None
    autor: Optional[str] = None


class EstudioResponse(BaseModel):
    """Respuesta básica con info del estudio"""
    id: int
    numero_estudio: str
    organizacion: str
    estado: str
    fecha: datetime
    porcentaje_completado: float
    fase_actual: str

    class Config:
        from_attributes = True


# ============================================================================
# ESQUEMAS PARA PROBLEMA (Párrafo A)
# ============================================================================

class ProblemaRequest(BaseModel):
    """Request para definir/actualizar el problema"""
    efectos_adversos: Optional[str] = None
    causas: Optional[str] = None
    tarea_que: Optional[str] = None
    tarea_ambito: Optional[str] = None
    tarea_cuando: Optional[str] = None
    proposito: Optional[str] = None
    usar_asistente_ia: bool = True  # Si True, usa IA para refinar


class ProblemaResponse(BaseModel):
    """Respuesta con el problema definido"""
    efectos_adversos: str
    causas: str
    tarea_que: str
    tarea_ambito: str
    tarea_cuando: str
    proposito: str
    enunciado_problema: str
    validacion: dict


# ============================================================================
# ESQUEMAS PARA FACTORES (Párrafo B)
# ============================================================================

class CriterioRequest(BaseModel):
    """Request para agregar un criterio"""
    texto: str
    es_critico: bool = True
    justificacion: Optional[str] = None


class HechoRequest(BaseModel):
    """Request para agregar un hecho"""
    texto: str
    fuente: Optional[str] = None
    verificado: bool = False


class HipotesisRequest(BaseModel):
    """Request para agregar una hipótesis"""
    texto: str
    impacto_si_falla: Optional[str] = None


class DefinicionRequest(BaseModel):
    """Request para agregar una definición"""
    termino: str
    definicion: str
    fuente: Optional[str] = None


class FactoresRequest(BaseModel):
    """Request para actualizar factores"""
    criterios_criticos: Optional[List[CriterioRequest]] = None
    criterios_deseables: Optional[List[CriterioRequest]] = None
    hechos: Optional[List[HechoRequest]] = None
    hipotesis: Optional[List[HipotesisRequest]] = None
    definiciones: Optional[List[DefinicionRequest]] = None
    usar_asistente_ia: bool = True


class FactoresResponse(BaseModel):
    """Respuesta con los factores"""
    criterios_criticos: List[dict]
    criterios_deseables: List[dict]
    hechos: List[dict]
    hipotesis: List[dict]
    definiciones: List[dict]
    validacion: dict
    sugerencias_ia: Optional[dict] = None


# ============================================================================
# ESQUEMAS PARA SOLUCIONES (Párrafo C)
# ============================================================================

class SolucionRequest(BaseModel):
    """Request para agregar una solución"""
    que: str
    donde: str
    cuando: str
    es_combinada: bool = False
    soluciones_componentes: Optional[List[int]] = None


class GenerarSolucionesRequest(BaseModel):
    """Request para generar soluciones con IA"""
    num_soluciones: int = 3
    usar_asistente_ia: bool = True


class SolucionResponse(BaseModel):
    """Respuesta con una solución"""
    id: int
    descripcion: str
    que: str
    donde: str
    cuando: str
    es_combinada: bool
    descartada: bool
    validacion: dict


# ============================================================================
# ESQUEMAS PARA ANÁLISIS AFA
# ============================================================================

class AnalisisAFARequest(BaseModel):
    """Request para realizar análisis AFA"""
    solucion_id: int
    usar_asistente_ia: bool = True


class AnalisisAFAResponse(BaseModel):
    """Respuesta con análisis AFA"""
    solucion_id: int
    adecuabilidad: dict
    factibilidad: dict
    aceptabilidad: dict
    cumple_criterios_criticos: bool
    criterios_incumplidos: List[str]
    ventajas: List[str]
    desventajas: List[str]


class GenerarAnalisisComplet oRequest(BaseModel):
    """Request para generar análisis AFA de todas las soluciones"""
    usar_asistente_ia: bool = True


# ============================================================================
# ESQUEMAS PARA CONCLUSIÓN Y ACCIONES
# ============================================================================

class GenerarConclusionRequest(BaseModel):
    """Request para generar conclusión"""
    solucion_recomendada_id: int
    usar_asistente_ia: bool = True


class ConclusionResponse(BaseModel):
    """Respuesta con la conclusión"""
    solucion_recomendada_id: int
    texto_conclusion: str
    soluciones_alternas_ids: List[int]
    condiciones_alternas: Optional[str]


class GenerarAccionesRequest(BaseModel):
    """Request para generar acciones recomendadas"""
    usar_asistente_ia: bool = True


class AccionResponse(BaseModel):
    """Respuesta con una acción"""
    destinatario: str
    texto: str
    referencia_anexo: Optional[str]
    orden: int


class AccionesResponse(BaseModel):
    """Respuesta con todas las acciones"""
    acciones: List[AccionResponse]
    acciones_alternas: List[AccionResponse]
    validacion: dict


# ============================================================================
# ESQUEMAS PARA DOCUMENTO
# ============================================================================

class GenerarDocumentoRequest(BaseModel):
    """Request para generar documento final"""
    formato: str = "markdown"  # markdown, html, json


class DocumentoResponse(BaseModel):
    """Respuesta con el documento generado"""
    contenido: str
    formato: str
    nombre_archivo: str


# ============================================================================
# ESQUEMAS DE ERROR
# ============================================================================

class ErrorResponse(BaseModel):
    """Respuesta de error estándar"""
    error: str
    detalle: Optional[str] = None
    codigo: Optional[str] = None
