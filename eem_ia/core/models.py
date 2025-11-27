"""
Modelos Pydantic para Estudios de Estado Mayor.
Define la estructura doctrinaria completa del E.E.M.
"""
from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class EstadoEstudio(str, Enum):
    """Estados posibles de un Estudio EEM"""
    BORRADOR = "borrador"
    EN_ANALISIS = "en_analisis"
    LISTO_PARA_FIRMA = "listo_para_firma"
    FIRMADO = "firmado"


class GradoAdecuabilidad(str, Enum):
    """Grados de adecuabilidad según doctrina"""
    ADECUADA = "ADECUADA"
    PARCIALMENTE = "PARCIALMENTE ADECUADA"
    INADECUADA = "INADECUADA"


class GradoFactibilidad(str, Enum):
    """Grados de factibilidad según doctrina"""
    FACTIBLE = "FACTIBLE"
    PARCIALMENTE = "PARCIALMENTE FACTIBLE"
    NO_FACTIBLE = "NO FACTIBLE"


class GradoAceptabilidad(str, Enum):
    """Grados de aceptabilidad según doctrina"""
    ACEPTABLE = "ACEPTABLE"
    PARCIALMENTE = "PARCIALMENTE ACEPTABLE"
    INACEPTABLE = "INACEPTABLE"


# ============================================================================
# MODELOS PARA PROBLEMA (A)
# ============================================================================

class Problema(BaseModel):
    """Modelo para el párrafo A - PROBLEMA"""
    efectos_adversos: str = Field(..., description="¿Qué está errado?")
    causas: str = Field(..., description="¿Por qué está errado?")
    tarea_que: str = Field(..., description="QUÉ se debe hacer (verbo infinitivo)")
    tarea_ambito: str = Field(..., description="DÓNDE/QUIÉN (ámbito de la tarea)")
    tarea_cuando: str = Field(..., description="CUÁNDO (tiempo)")
    proposito: str = Field(..., description="PARA QUÉ se debe hacer")
    enunciado_problema: str = Field(
        default="",
        description="TAREA, a fin de PROPÓSITO (se construye automáticamente)"
    )

    @field_validator('tarea_que')
    @classmethod
    def validar_verbo_infinitivo(cls, v: str) -> str:
        """Valida que la tarea comience con verbo en infinitivo"""
        if not v:
            raise ValueError("La tarea no puede estar vacía")
        # Lista de terminaciones comunes de infinitivos en español
        infinitivo_terminaciones = ('ar', 'er', 'ir')
        primera_palabra = v.strip().split()[0].lower()
        if not any(primera_palabra.endswith(term) for term in infinitivo_terminaciones):
            raise ValueError(
                f"La tarea debe comenzar con verbo en infinitivo (ar/er/ir): '{primera_palabra}'"
            )
        return v

    def construir_enunciado(self) -> str:
        """Construye el enunciado del problema según fórmula doctrinaria"""
        tarea_completa = f"{self.tarea_que} {self.tarea_ambito} {self.tarea_cuando}".strip()
        self.enunciado_problema = f"{tarea_completa}, a fin de {self.proposito}"
        return self.enunciado_problema


# ============================================================================
# MODELOS PARA FACTORES (B)
# ============================================================================

class Criterio(BaseModel):
    """Criterio (crítico o deseable)"""
    texto: str
    es_critico: bool = True
    justificacion: Optional[str] = None

    @field_validator('texto')
    @classmethod
    def validar_criterio(cls, v: str) -> str:
        """Valida redacción del criterio"""
        if not v:
            raise ValueError("El criterio no puede estar vacío")
        return v


class Hecho(BaseModel):
    """Hecho comprobable"""
    texto: str
    fuente: Optional[str] = None
    verificado: bool = False


class Hipotesis(BaseModel):
    """Hipótesis necesaria para el estudio"""
    texto: str
    fue_confirmada: Optional[bool] = None
    impacto_si_falla: Optional[str] = None

    @field_validator('texto')
    @classmethod
    def validar_tiempo_futuro(cls, v: str) -> str:
        """Valida que la hipótesis esté en futuro del indicativo"""
        if not v:
            raise ValueError("La hipótesis no puede estar vacía")
        # Verificación básica de verbos en futuro
        palabras_futuro = ['será', 'serán', 'estará', 'estarán', 'podrá', 'podrán',
                          'habrá', 'habrán', 'tendrá', 'tendrán', 'permitirá', 'permitirán']
        if not any(palabra in v.lower() for palabra in palabras_futuro):
            raise ValueError(
                "La hipótesis debe estar en futuro del indicativo (ej: 'El recurso estará disponible...')"
            )
        return v


class Definicion(BaseModel):
    """Definición técnica necesaria"""
    termino: str
    definicion: str
    fuente: Optional[str] = None


class Factores(BaseModel):
    """Modelo para el párrafo B - FACTORES RELACIONADOS CON EL PROBLEMA"""
    criterios_criticos: List[Criterio] = Field(default_factory=list)
    criterios_deseables: List[Criterio] = Field(default_factory=list)
    hechos: List[Hecho] = Field(default_factory=list)
    hipotesis: List[Hipotesis] = Field(default_factory=list)
    definiciones: List[Definicion] = Field(default_factory=list)


# ============================================================================
# MODELOS PARA DISCUSIÓN (C)
# ============================================================================

class Solucion(BaseModel):
    """Posible solución al problema"""
    id: Optional[int] = None
    descripcion: str = Field(..., description="Descripción en infinitivo: QUÉ/DÓNDE/CUÁNDO")
    que: str = Field(..., description="QUÉ acción (verbo infinitivo)")
    donde: str = Field(..., description="DÓNDE/ámbito")
    cuando: str = Field(..., description="CUÁNDO/plazo")
    es_combinada: bool = False
    soluciones_componentes: List[int] = Field(default_factory=list, description="IDs si es combinada")
    descartada: bool = False
    motivo_descarte: Optional[str] = None

    @field_validator('que')
    @classmethod
    def validar_verbo_infinitivo_que(cls, v: str) -> str:
        """Valida que QUÉ comience con verbo en infinitivo"""
        if not v:
            raise ValueError("El QUÉ no puede estar vacío")
        infinitivo_terminaciones = ('ar', 'er', 'ir')
        primera_palabra = v.strip().split()[0].lower()
        if not any(primera_palabra.endswith(term) for term in infinitivo_terminaciones):
            raise ValueError(
                f"El QUÉ debe comenzar con verbo en infinitivo: '{primera_palabra}'"
            )
        return v


class DetalleAdecuabilidad(BaseModel):
    """Detalle del análisis de Adecuabilidad"""
    afinidad: str = Field(..., description="¿Solución y tarea misma naturaleza?")
    integridad: str = Field(..., description="¿Cuánto del QUÉ atiende?")
    ambito: str = Field(..., description="¿Cuánto del DÓNDE atiende?")
    oportunidad: str = Field(..., description="¿Cumple el CUÁNDO?")


class DetalleFactibilidad(BaseModel):
    """Detalle del análisis de Factibilidad"""
    disponibilidad: str = Field(..., description="Recursos suficientes")
    calidad: str = Field(..., description="Capacidades técnicas/humanas")
    ambiente: str = Field(..., description="Espacio, condiciones físicas, contexto")


class DetalleAceptabilidad(BaseModel):
    """Detalle del análisis de Aceptabilidad"""
    costo: str = Field(..., description="Análisis de costo")
    beneficio: str = Field(..., description="Análisis de beneficio")
    riesgo: str = Field(..., description="Análisis de riesgo")
    efectos_con_exito: str = Field(..., description="Efectos si la solución tiene éxito")
    efectos_sin_exito: str = Field(..., description="Efectos si la solución falla")


class AnalisisAFA(BaseModel):
    """Análisis AFA completo de una solución"""
    solucion_id: int

    # Adecuabilidad
    adecuabilidad_grado: GradoAdecuabilidad
    adecuabilidad_detalle: DetalleAdecuabilidad
    adecuabilidad_justificacion: str

    # Factibilidad
    factibilidad_grado: GradoFactibilidad
    factibilidad_detalle: DetalleFactibilidad
    factibilidad_justificacion: str

    # Aceptabilidad
    aceptabilidad_grado: GradoAceptabilidad
    aceptabilidad_detalle: DetalleAceptabilidad
    aceptabilidad_justificacion: str

    # Evaluación global
    cumple_criterios_criticos: bool = True
    criterios_criticos_incumplidos: List[str] = Field(default_factory=list)


class VentajasDesventajas(BaseModel):
    """Ventajas y desventajas de una solución"""
    solucion_id: int
    ventajas: List[str] = Field(default_factory=list)
    desventajas: List[str] = Field(default_factory=list)


class Consideraciones(BaseModel):
    """Consideraciones y comparación de soluciones"""
    comparacion_sintetica: str = Field(..., description="Comparación entre soluciones")
    soluciones_recomendadas_orden: List[int] = Field(
        ...,
        description="IDs de soluciones en orden de preferencia"
    )
    justificacion_orden: str = Field(..., description="Justificación del orden recomendado")
    soluciones_combinadas_analizadas: List[Solucion] = Field(default_factory=list)


# ============================================================================
# MODELOS PARA CONCLUSIÓN (D)
# ============================================================================

class Conclusion(BaseModel):
    """Modelo para el párrafo D - CONCLUSIÓN"""
    solucion_recomendada_id: int
    texto_conclusion: str = Field(..., description="Conclusión doctrinaria")
    soluciones_alternas_ids: List[int] = Field(
        default_factory=list,
        description="Soluciones alternas si hipótesis críticas fallan"
    )
    condiciones_soluciones_alternas: Optional[str] = None


# ============================================================================
# MODELOS PARA ACCIONES RECOMENDADAS (E)
# ============================================================================

class Accion(BaseModel):
    """Acción recomendada"""
    destinatario: str = Field(..., description="A quién va dirigida")
    texto: str = Field(..., description="Acción en infinitivo")
    referencia_anexo: Optional[str] = None
    orden: int = Field(default=1, description="Orden de la acción")

    @field_validator('texto')
    @classmethod
    def validar_verbo_infinitivo_accion(cls, v: str) -> str:
        """Valida que la acción comience con verbo en infinitivo"""
        if not v:
            raise ValueError("La acción no puede estar vacía")
        infinitivo_terminaciones = ('ar', 'er', 'ir')
        primera_palabra = v.strip().split()[0].lower()
        if not any(primera_palabra.endswith(term) for term in infinitivo_terminaciones):
            raise ValueError(
                f"La acción debe comenzar con verbo en infinitivo: '{primera_palabra}'"
            )
        return v


class AccionesRecomendadas(BaseModel):
    """Modelo para el párrafo E - ACCIONES RECOMENDADAS"""
    acciones: List[Accion] = Field(default_factory=list)
    acciones_alternas: List[Accion] = Field(
        default_factory=list,
        description="Acciones si se activan soluciones alternas"
    )


# ============================================================================
# MODELO PRINCIPAL: ESTUDIO EEM
# ============================================================================

class EstudioEEM(BaseModel):
    """Modelo completo del Estudio de Estado Mayor"""
    # Encabezamiento
    id: Optional[int] = None
    organizacion: str = Field(..., description="Organización o reparto")
    lugar: str = Field(..., description="Lugar de elaboración")
    fecha: datetime = Field(default_factory=datetime.now)
    numero_estudio: str = Field(..., description="Ej: 001/2025")
    calificacion: Optional[str] = Field(default="RESERVADO", description="Clasificación de seguridad")
    referencias: List[str] = Field(default_factory=list, description="Referencias a documentos")

    # Estado del estudio
    estado: EstadoEstudio = Field(default=EstadoEstudio.BORRADOR)

    # Directriz de comandante (contexto inicial)
    directriz_comandante: Optional[str] = None
    situacion_inicial: Optional[str] = None

    # Cuerpo del E.E.M. (5 párrafos obligatorios)
    problema: Optional[Problema] = None
    factores: Factores = Field(default_factory=Factores)
    soluciones: List[Solucion] = Field(default_factory=list)
    analisis_afa: List[AnalisisAFA] = Field(default_factory=list)
    ventajas_desventajas: List[VentajasDesventajas] = Field(default_factory=list)
    consideraciones: Optional[Consideraciones] = None
    conclusion: Optional[Conclusion] = None
    acciones_recomendadas: Optional[AccionesRecomendadas] = None

    # Anexos
    anexos: List[str] = Field(default_factory=list, description="Lista de anexos")

    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    autor: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "organizacion": "COMANDO DE EDUCACIÓN Y DOCTRINA",
                "lugar": "Buenos Aires",
                "numero_estudio": "001/2025",
                "calificacion": "RESERVADO",
                "directriz_comandante": "Mejorar el proceso de planificación operacional",
                "estado": "borrador"
            }
        }

    def validar_completitud(self) -> dict:
        """Valida si el estudio está completo para pasar a estado LISTO_PARA_FIRMA"""
        errores = []

        if not self.problema:
            errores.append("Falta definir el PROBLEMA")

        if not self.factores.criterios_criticos:
            errores.append("Faltan CRITERIOS CRÍTICOS")

        if not self.soluciones:
            errores.append("Faltan POSIBLES SOLUCIONES")

        if not self.analisis_afa:
            errores.append("Falta realizar ANÁLISIS AFA")

        if not self.conclusion:
            errores.append("Falta la CONCLUSIÓN")

        if not self.acciones_recomendadas or not self.acciones_recomendadas.acciones:
            errores.append("Faltan ACCIONES RECOMENDADAS")

        return {
            "completo": len(errores) == 0,
            "errores": errores
        }
