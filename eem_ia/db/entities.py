"""
Entidades SQLAlchemy para persistencia de Estudios de Estado Mayor.
Mapea los modelos Pydantic a tablas de base de datos.
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean,
    ForeignKey, Enum as SQLEnum, JSON, Float
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
import enum

Base = declarative_base()


# ============================================================================
# ENUMS
# ============================================================================

class EstadoEstudioEnum(str, enum.Enum):
    BORRADOR = "borrador"
    EN_ANALISIS = "en_analisis"
    LISTO_PARA_FIRMA = "listo_para_firma"
    FIRMADO = "firmado"


class GradoAdecuabilidadEnum(str, enum.Enum):
    ADECUADA = "ADECUADA"
    PARCIALMENTE = "PARCIALMENTE ADECUADA"
    INADECUADA = "INADECUADA"


class GradoFactibilidadEnum(str, enum.Enum):
    FACTIBLE = "FACTIBLE"
    PARCIALMENTE = "PARCIALMENTE FACTIBLE"
    NO_FACTIBLE = "NO FACTIBLE"


class GradoAceptabilidadEnum(str, enum.Enum):
    ACEPTABLE = "ACEPTABLE"
    PARCIALMENTE = "PARCIALMENTE ACEPTABLE"
    INACEPTABLE = "INACEPTABLE"


# ============================================================================
# TABLA PRINCIPAL: ESTUDIO EEM
# ============================================================================

class EstudioEEMEntity(Base):
    __tablename__ = "estudios_eem"

    id = Column(Integer, primary_key=True, index=True)

    # Encabezamiento
    organizacion = Column(String(255), nullable=False)
    lugar = Column(String(255), nullable=False)
    fecha = Column(DateTime, default=func.now(), nullable=False)
    numero_estudio = Column(String(50), unique=True, nullable=False, index=True)
    calificacion = Column(String(50), default="RESERVADO")
    referencias = Column(JSON, default=list)  # Lista de referencias

    # Estado
    estado = Column(SQLEnum(EstadoEstudioEnum), default=EstadoEstudioEnum.BORRADOR)

    # Contexto inicial
    directriz_comandante = Column(Text, nullable=True)
    situacion_inicial = Column(Text, nullable=True)

    # Anexos
    anexos = Column(JSON, default=list)

    # Metadata
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    autor = Column(String(255), nullable=True)

    # Relaciones
    problema = relationship("ProblemaEntity", back_populates="estudio", uselist=False, cascade="all, delete-orphan")
    criterios = relationship("CriterioEntity", back_populates="estudio", cascade="all, delete-orphan")
    hechos = relationship("HechoEntity", back_populates="estudio", cascade="all, delete-orphan")
    hipotesis = relationship("HipotesisEntity", back_populates="estudio", cascade="all, delete-orphan")
    definiciones = relationship("DefinicionEntity", back_populates="estudio", cascade="all, delete-orphan")
    soluciones = relationship("SolucionEntity", back_populates="estudio", cascade="all, delete-orphan")
    analisis_afa = relationship("AnalisisAFAEntity", back_populates="estudio", cascade="all, delete-orphan")
    ventajas_desventajas = relationship("VentajasDesventajasEntity", back_populates="estudio", cascade="all, delete-orphan")
    consideraciones = relationship("ConsideracionesEntity", back_populates="estudio", uselist=False, cascade="all, delete-orphan")
    conclusion = relationship("ConclusionEntity", back_populates="estudio", uselist=False, cascade="all, delete-orphan")
    acciones = relationship("AccionEntity", back_populates="estudio", cascade="all, delete-orphan")


# ============================================================================
# PÁRRAFO A: PROBLEMA
# ============================================================================

class ProblemaEntity(Base):
    __tablename__ = "problemas"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), unique=True, nullable=False)

    efectos_adversos = Column(Text, nullable=False)
    causas = Column(Text, nullable=False)
    tarea_que = Column(String(500), nullable=False)
    tarea_ambito = Column(String(500), nullable=False)
    tarea_cuando = Column(String(500), nullable=False)
    proposito = Column(Text, nullable=False)
    enunciado_problema = Column(Text, nullable=False)

    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="problema")


# ============================================================================
# PÁRRAFO B: FACTORES
# ============================================================================

class CriterioEntity(Base):
    __tablename__ = "criterios"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), nullable=False)

    texto = Column(Text, nullable=False)
    es_critico = Column(Boolean, default=True)
    justificacion = Column(Text, nullable=True)

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="criterios")


class HechoEntity(Base):
    __tablename__ = "hechos"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), nullable=False)

    texto = Column(Text, nullable=False)
    fuente = Column(String(500), nullable=True)
    verificado = Column(Boolean, default=False)

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="hechos")


class HipotesisEntity(Base):
    __tablename__ = "hipotesis"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), nullable=False)

    texto = Column(Text, nullable=False)
    fue_confirmada = Column(Boolean, nullable=True)
    impacto_si_falla = Column(Text, nullable=True)

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="hipotesis")


class DefinicionEntity(Base):
    __tablename__ = "definiciones"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), nullable=False)

    termino = Column(String(255), nullable=False)
    definicion = Column(Text, nullable=False)
    fuente = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="definiciones")


# ============================================================================
# PÁRRAFO C: DISCUSIÓN - SOLUCIONES
# ============================================================================

class SolucionEntity(Base):
    __tablename__ = "soluciones"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), nullable=False)

    descripcion = Column(Text, nullable=False)
    que = Column(String(500), nullable=False)
    donde = Column(String(500), nullable=False)
    cuando = Column(String(500), nullable=False)
    es_combinada = Column(Boolean, default=False)
    soluciones_componentes = Column(JSON, default=list)  # IDs de soluciones componentes
    descartada = Column(Boolean, default=False)
    motivo_descarte = Column(Text, nullable=True)

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="soluciones")


# ============================================================================
# PÁRRAFO C: DISCUSIÓN - ANÁLISIS AFA
# ============================================================================

class AnalisisAFAEntity(Base):
    __tablename__ = "analisis_afa"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), nullable=False)
    solucion_id = Column(Integer, ForeignKey("soluciones.id"), nullable=False)

    # Adecuabilidad
    adecuabilidad_grado = Column(SQLEnum(GradoAdecuabilidadEnum), nullable=False)
    adecuabilidad_afinidad = Column(Text, nullable=False)
    adecuabilidad_integridad = Column(Text, nullable=False)
    adecuabilidad_ambito = Column(Text, nullable=False)
    adecuabilidad_oportunidad = Column(Text, nullable=False)
    adecuabilidad_justificacion = Column(Text, nullable=False)

    # Factibilidad
    factibilidad_grado = Column(SQLEnum(GradoFactibilidadEnum), nullable=False)
    factibilidad_disponibilidad = Column(Text, nullable=False)
    factibilidad_calidad = Column(Text, nullable=False)
    factibilidad_ambiente = Column(Text, nullable=False)
    factibilidad_justificacion = Column(Text, nullable=False)

    # Aceptabilidad
    aceptabilidad_grado = Column(SQLEnum(GradoAceptabilidadEnum), nullable=False)
    aceptabilidad_costo = Column(Text, nullable=False)
    aceptabilidad_beneficio = Column(Text, nullable=False)
    aceptabilidad_riesgo = Column(Text, nullable=False)
    aceptabilidad_efectos_con_exito = Column(Text, nullable=False)
    aceptabilidad_efectos_sin_exito = Column(Text, nullable=False)
    aceptabilidad_justificacion = Column(Text, nullable=False)

    # Evaluación global
    cumple_criterios_criticos = Column(Boolean, default=True)
    criterios_criticos_incumplidos = Column(JSON, default=list)

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="analisis_afa")


# ============================================================================
# PÁRRAFO C: VENTAJAS Y DESVENTAJAS
# ============================================================================

class VentajasDesventajasEntity(Base):
    __tablename__ = "ventajas_desventajas"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), nullable=False)
    solucion_id = Column(Integer, ForeignKey("soluciones.id"), nullable=False)

    ventajas = Column(JSON, default=list)  # Lista de ventajas
    desventajas = Column(JSON, default=list)  # Lista de desventajas

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="ventajas_desventajas")


# ============================================================================
# PÁRRAFO C: CONSIDERACIONES
# ============================================================================

class ConsideracionesEntity(Base):
    __tablename__ = "consideraciones"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), unique=True, nullable=False)

    comparacion_sintetica = Column(Text, nullable=False)
    soluciones_recomendadas_orden = Column(JSON, nullable=False)  # Lista de IDs en orden
    justificacion_orden = Column(Text, nullable=False)
    soluciones_combinadas_analizadas = Column(JSON, default=list)  # Lista de soluciones combinadas

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="consideraciones")


# ============================================================================
# PÁRRAFO D: CONCLUSIÓN
# ============================================================================

class ConclusionEntity(Base):
    __tablename__ = "conclusiones"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), unique=True, nullable=False)

    solucion_recomendada_id = Column(Integer, ForeignKey("soluciones.id"), nullable=False)
    texto_conclusion = Column(Text, nullable=False)
    soluciones_alternas_ids = Column(JSON, default=list)
    condiciones_soluciones_alternas = Column(Text, nullable=True)

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="conclusion")


# ============================================================================
# PÁRRAFO E: ACCIONES RECOMENDADAS
# ============================================================================

class AccionEntity(Base):
    __tablename__ = "acciones"

    id = Column(Integer, primary_key=True, index=True)
    estudio_id = Column(Integer, ForeignKey("estudios_eem.id"), nullable=False)

    destinatario = Column(String(255), nullable=False)
    texto = Column(Text, nullable=False)
    referencia_anexo = Column(String(255), nullable=True)
    orden = Column(Integer, default=1)
    es_alterna = Column(Boolean, default=False)  # Si es acción para solución alterna

    created_at = Column(DateTime, default=func.now())

    estudio = relationship("EstudioEEMEntity", back_populates="acciones")
