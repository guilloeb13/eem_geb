"""
Rutas de la API para gestión de Estudios de Estado Mayor.
Define todos los endpoints RESTful para el sistema EEM-IA.
"""
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.database import get_db
from db.entities import (
    EstudioEEMEntity, ProblemaEntity, CriterioEntity, HechoEntity,
    HipotesisEntity, DefinicionEntity, SolucionEntity, AnalisisAFAEntity,
    VentajasDesventajasEntity, ConsideracionesEntity, ConclusionEntity, AccionEntity
)
from core.models import EstudioEEM, Problema, Solucion
from core.workflow import WorkflowEEM
from doctrinal.problem_logic import ProblemLogic
from doctrinal.factors_logic import FactorsLogic
from doctrinal.discussion_logic import DiscussionLogic
from doctrinal.conclusion_logic import ConclusionLogic
from doctrinal.actions_logic import ActionsLogic
from ai.llm_client import LLMClient
from api import schemas

router = APIRouter(prefix="/eem", tags=["Estudios EEM"])

# Cliente IA (singleton)
llm_client = LLMClient()


# ============================================================================
# ENDPOINTS PARA ESTUDIOS
# ============================================================================

@router.post("/estudios", response_model=schemas.EstudioResponse, status_code=status.HTTP_201_CREATED)
def crear_estudio(
    request: schemas.EstudioCreateRequest,
    db: Session = Depends(get_db)
):
    """
    Crea un nuevo Estudio de Estado Mayor.
    """
    # Verificar que el número de estudio no exista
    existente = db.query(EstudioEEMEntity).filter(
        EstudioEEMEntity.numero_estudio == request.numero_estudio
    ).first()

    if existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un estudio con número {request.numero_estudio}"
        )

    # Crear entidad
    estudio = EstudioEEMEntity(
        organizacion=request.organizacion,
        lugar=request.lugar,
        numero_estudio=request.numero_estudio,
        calificacion=request.calificacion,
        directriz_comandante=request.directriz_comandante,
        situacion_inicial=request.situacion_inicial,
        autor=request.autor,
        referencias=[]
    )

    db.add(estudio)
    db.commit()
    db.refresh(estudio)

    return schemas.EstudioResponse(
        id=estudio.id,
        numero_estudio=estudio.numero_estudio,
        organizacion=estudio.organizacion,
        estado=estudio.estado.value,
        fecha=estudio.fecha,
        porcentaje_completado=0.0,
        fase_actual="inicio"
    )


@router.get("/estudios/{estudio_id}", response_model=dict)
def obtener_estudio(estudio_id: int, db: Session = Depends(get_db)):
    """
    Obtiene el estado completo de un estudio en formato JSON.
    """
    estudio = db.query(EstudioEEMEntity).filter(EstudioEEMEntity.id == estudio_id).first()

    if not estudio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Estudio {estudio_id} no encontrado"
        )

    # Construir respuesta completa
    return {
        "id": estudio.id,
        "encabezamiento": {
            "organizacion": estudio.organizacion,
            "lugar": estudio.lugar,
            "fecha": estudio.fecha.isoformat(),
            "numero_estudio": estudio.numero_estudio,
            "calificacion": estudio.calificacion,
            "referencias": estudio.referencias
        },
        "estado": estudio.estado.value,
        "problema": _serializar_problema(estudio.problema) if estudio.problema else None,
        "factores": _serializar_factores(estudio),
        "soluciones": _serializar_soluciones(estudio.soluciones),
        "analisis_afa": _serializar_analisis_afa(estudio.analisis_afa),
        "consideraciones": _serializar_consideraciones(estudio.consideraciones),
        "conclusion": _serializar_conclusion(estudio.conclusion),
        "acciones": _serializar_acciones(estudio.acciones),
        "progreso": _obtener_progreso(estudio)
    }


# ============================================================================
# ENDPOINTS PARA PROBLEMA (Párrafo A)
# ============================================================================

@router.post("/estudios/{estudio_id}/problema", response_model=schemas.ProblemaResponse)
def definir_problema(
    estudio_id: int,
    request: schemas.ProblemaRequest,
    db: Session = Depends(get_db)
):
    """
    Define o actualiza el PROBLEMA del estudio.
    Puede usar asistente IA para ayudar en la formulación.
    """
    estudio = db.query(EstudioEEMEntity).filter(EstudioEEMEntity.id == estudio_id).first()
    if not estudio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Estudio no encontrado")

    # Si usa asistente IA y hay situación inicial
    if request.usar_asistente_ia and estudio.situacion_inicial:
        try:
            ia_response = llm_client.analyze_problem_context(
                situacion=estudio.situacion_inicial,
                directriz=estudio.directriz_comandante
            )

            # Usar sugerencias de IA si no se proporcionaron datos
            if not request.efectos_adversos:
                request.efectos_adversos = ia_response.get("efectos_adversos", "")
            if not request.causas:
                request.causas = ia_response.get("causas", "")
            if not request.tarea_que:
                request.tarea_que = ia_response.get("tarea_que", "")
            if not request.tarea_ambito:
                request.tarea_ambito = ia_response.get("tarea_ambito", "")
            if not request.tarea_cuando:
                request.tarea_cuando = ia_response.get("tarea_cuando", "")
            if not request.proposito:
                request.proposito = ia_response.get("proposito", "")
        except Exception as e:
            # Si IA falla, continuar sin ella
            pass

    # Construir problema
    try:
        problema = ProblemLogic.construir_problema(
            efectos_adversos=request.efectos_adversos or "",
            causas=request.causas or "",
            tarea_que=request.tarea_que or "",
            tarea_ambito=request.tarea_ambito or "",
            tarea_cuando=request.tarea_cuando or "",
            proposito=request.proposito or ""
        )

        # Validar
        validacion = ProblemLogic.validar_problema(problema)

        # Guardar en BD
        if estudio.problema:
            # Actualizar existente
            estudio.problema.efectos_adversos = problema.efectos_adversos
            estudio.problema.causas = problema.causas
            estudio.problema.tarea_que = problema.tarea_que
            estudio.problema.tarea_ambito = problema.tarea_ambito
            estudio.problema.tarea_cuando = problema.tarea_cuando
            estudio.problema.proposito = problema.proposito
            estudio.problema.enunciado_problema = problema.enunciado_problema
        else:
            # Crear nuevo
            problema_entity = ProblemaEntity(
                estudio_id=estudio_id,
                efectos_adversos=problema.efectos_adversos,
                causas=problema.causas,
                tarea_que=problema.tarea_que,
                tarea_ambito=problema.tarea_ambito,
                tarea_cuando=problema.tarea_cuando,
                proposito=problema.proposito,
                enunciado_problema=problema.enunciado_problema
            )
            db.add(problema_entity)

        db.commit()

        return schemas.ProblemaResponse(
            efectos_adversos=problema.efectos_adversos,
            causas=problema.causas,
            tarea_que=problema.tarea_que,
            tarea_ambito=problema.tarea_ambito,
            tarea_cuando=problema.tarea_cuando,
            proposito=problema.proposito,
            enunciado_problema=problema.enunciado_problema,
            validacion=validacion
        )

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ============================================================================
# ENDPOINTS PARA FACTORES (Párrafo B)
# ============================================================================

@router.post("/estudios/{estudio_id}/factores", response_model=schemas.FactoresResponse)
def actualizar_factores(
    estudio_id: int,
    request: schemas.FactoresRequest,
    db: Session = Depends(get_db)
):
    """
    Actualiza los FACTORES del estudio (criterios, hechos, hipótesis, definiciones).
    Puede usar IA para sugerir factores basados en el problema.
    """
    estudio = db.query(EstudioEEMEntity).filter(EstudioEEMEntity.id == estudio_id).first()
    if not estudio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Estudio no encontrado")

    if not estudio.problema:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debe definir el PROBLEMA antes de los FACTORES"
        )

    sugerencias_ia = None

    # Si usa asistente IA
    if request.usar_asistente_ia:
        try:
            # Sugerir criterios
            if not request.criterios_criticos and not request.criterios_deseables:
                ia_criterios = llm_client.suggest_criteria(
                    enunciado_problema=estudio.problema.enunciado_problema,
                    directriz=estudio.directriz_comandante
                )
                sugerencias_ia = {"criterios": ia_criterios}

            # Sugerir hechos
            if not request.hechos:
                ia_hechos = llm_client.suggest_facts(
                    enunciado_problema=estudio.problema.enunciado_problema,
                    contexto=estudio.situacion_inicial
                )
                if sugerencias_ia:
                    sugerencias_ia["hechos"] = ia_hechos
                else:
                    sugerencias_ia = {"hechos": ia_hechos}

        except Exception as e:
            pass

    # Agregar criterios críticos
    if request.criterios_criticos:
        for criterio_req in request.criterios_criticos:
            criterio = CriterioEntity(
                estudio_id=estudio_id,
                texto=criterio_req.texto,
                es_critico=True,
                justificacion=criterio_req.justificacion
            )
            db.add(criterio)

    # Agregar criterios deseables
    if request.criterios_deseables:
        for criterio_req in request.criterios_deseables:
            criterio = CriterioEntity(
                estudio_id=estudio_id,
                texto=criterio_req.texto,
                es_critico=False,
                justificacion=criterio_req.justificacion
            )
            db.add(criterio)

    # Agregar hechos
    if request.hechos:
        for hecho_req in request.hechos:
            hecho = HechoEntity(
                estudio_id=estudio_id,
                texto=hecho_req.texto,
                fuente=hecho_req.fuente,
                verificado=hecho_req.verificado
            )
            db.add(hecho)

    # Agregar hipótesis
    if request.hipotesis:
        for hip_req in request.hipotesis:
            hipotesis = HipotesisEntity(
                estudio_id=estudio_id,
                texto=hip_req.texto,
                impacto_si_falla=hip_req.impacto_si_falla
            )
            db.add(hipotesis)

    # Agregar definiciones
    if request.definiciones:
        for def_req in request.definiciones:
            definicion = DefinicionEntity(
                estudio_id=estudio_id,
                termino=def_req.termino,
                definicion=def_req.definicion,
                fuente=def_req.fuente
            )
            db.add(definicion)

    db.commit()

    # Recargar y serializar
    db.refresh(estudio)

    return schemas.FactoresResponse(
        criterios_criticos=_serializar_criterios(estudio.criterios, criticos=True),
        criterios_deseables=_serializar_criterios(estudio.criterios, criticos=False),
        hechos=_serializar_hechos(estudio.hechos),
        hipotesis=_serializar_hipotesis(estudio.hipotesis),
        definiciones=_serializar_definiciones(estudio.definiciones),
        validacion={"valido": True, "errores": [], "advertencias": []},
        sugerencias_ia=sugerencias_ia
    )


# ============================================================================
# ENDPOINTS PARA SOLUCIONES (Párrafo C)
# ============================================================================

@router.post("/estudios/{estudio_id}/soluciones/generar", response_model=List[schemas.SolucionResponse])
def generar_soluciones(
    estudio_id: int,
    request: schemas.GenerarSolucionesRequest,
    db: Session = Depends(get_db)
):
    """
    Genera POSIBLES SOLUCIONES usando IA o lógica heurística.
    """
    estudio = db.query(EstudioEEMEntity).filter(EstudioEEMEntity.id == estudio_id).first()
    if not estudio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Estudio no encontrado")

    if not estudio.problema:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debe definir el PROBLEMA antes de generar SOLUCIONES"
        )

    soluciones_generadas = []

    # Usar IA si está habilitado
    if request.usar_asistente_ia:
        try:
            criterios_texto = "\n".join([c.texto for c in estudio.criterios if c.es_critico])
            hechos_texto = "\n".join([h.texto for h in estudio.hechos])

            ia_response = llm_client.generate_solutions(
                enunciado_problema=estudio.problema.enunciado_problema,
                criterios_criticos=criterios_texto,
                hechos=hechos_texto
            )

            soluciones_ia = ia_response.get("soluciones", [])

            for sol in soluciones_ia[:request.num_soluciones]:
                solucion_entity = SolucionEntity(
                    estudio_id=estudio_id,
                    descripcion=sol.get("descripcion_completa", ""),
                    que=sol.get("que", ""),
                    donde=sol.get("donde", ""),
                    cuando=sol.get("cuando", "")
                )
                db.add(solucion_entity)
                soluciones_generadas.append(solucion_entity)

        except Exception as e:
            # Si IA falla, usar lógica heurística
            pass

    # Si no se generaron con IA, usar lógica heurística
    if not soluciones_generadas:
        from core.models import Problema as ProblemaModel
        problema_model = ProblemaModel(
            efectos_adversos=estudio.problema.efectos_adversos,
            causas=estudio.problema.causas,
            tarea_que=estudio.problema.tarea_que,
            tarea_ambito=estudio.problema.tarea_ambito,
            tarea_cuando=estudio.problema.tarea_cuando,
            proposito=estudio.problema.proposito,
            enunciado_problema=estudio.problema.enunciado_problema
        )

        variantes = DiscussionLogic.generar_variantes_solucion(problema_model, request.num_soluciones)

        for var in variantes:
            solucion_entity = SolucionEntity(
                estudio_id=estudio_id,
                descripcion=f"{var['que']} {var['donde']} {var['cuando']}",
                que=var['que'],
                donde=var['donde'],
                cuando=var['cuando']
            )
            db.add(solucion_entity)
            soluciones_generadas.append(solucion_entity)

    db.commit()

    # Retornar soluciones generadas
    return [
        schemas.SolucionResponse(
            id=sol.id,
            descripcion=sol.descripcion,
            que=sol.que,
            donde=sol.donde,
            cuando=sol.cuando,
            es_combinada=sol.es_combinada,
            descartada=sol.descartada,
            validacion={"valido": True, "errores": [], "advertencias": []}
        )
        for sol in soluciones_generadas
    ]


# ============================================================================
# ENDPOINTS PARA ANÁLISIS AFA
# ============================================================================

@router.post("/estudios/{estudio_id}/analisis/afa", response_model=List[schemas.AnalisisAFAResponse])
def realizar_analisis_afa(
    estudio_id: int,
    request: schemas.GenerarAnalisisCompletoRequest,
    db: Session = Depends(get_db)
):
    """
    Realiza el ANÁLISIS AFA de todas las soluciones no descartadas.
    """
    estudio = db.query(EstudioEEMEntity).filter(EstudioEEMEntity.id == estudio_id).first()
    if not estudio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Estudio no encontrado")

    if not estudio.soluciones:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debe generar SOLUCIONES antes del análisis AFA"
        )

    # Construir modelos
    from core.models import Problema as ProblemaModel, Factores, Criterio, Hecho, Hipotesis
    problema_model = ProblemaModel(
        efectos_adversos=estudio.problema.efectos_adversos,
        causas=estudio.problema.causas,
        tarea_que=estudio.problema.tarea_que,
        tarea_ambito=estudio.problema.tarea_ambito,
        tarea_cuando=estudio.problema.tarea_cuando,
        proposito=estudio.problema.proposito,
        enunciado_problema=estudio.problema.enunciado_problema
    )

    factores_model = Factores(
        criterios_criticos=[Criterio(texto=c.texto, es_critico=True) for c in estudio.criterios if c.es_critico],
        hechos=[Hecho(texto=h.texto) for h in estudio.hechos],
        hipotesis=[Hipotesis(texto=h.texto) for h in estudio.hipotesis]
    )

    resultados_afa = []

    # Analizar cada solución
    for solucion_entity in estudio.soluciones:
        if solucion_entity.descartada:
            continue

        from core.models import Solucion as SolucionModel
        solucion_model = SolucionModel(
            id=solucion_entity.id,
            descripcion=solucion_entity.descripcion,
            que=solucion_entity.que,
            donde=solucion_entity.donde,
            cuando=solucion_entity.cuando
        )

        # Realizar análisis AFA
        analisis = DiscussionLogic.realizar_analisis_afa_completo(
            solucion=solucion_model,
            solucion_id=solucion_entity.id,
            problema=problema_model,
            factores=factores_model
        )

        # Guardar en BD (simplificado, aquí deberías mapear correctamente)
        # ... (código de guardado en DB)

        # Extraer ventajas y desventajas
        vent_desv = DiscussionLogic.extraer_ventajas_desventajas(solucion_model, analisis)

        resultados_afa.append(
            schemas.AnalisisAFAResponse(
                solucion_id=solucion_entity.id,
                adecuabilidad={
                    "grado": analisis.adecuabilidad_grado.value,
                    "detalle": analisis.adecuabilidad_detalle.model_dump(),
                    "justificacion": analisis.adecuabilidad_justificacion
                },
                factibilidad={
                    "grado": analisis.factibilidad_grado.value,
                    "detalle": analisis.factibilidad_detalle.model_dump(),
                    "justificacion": analisis.factibilidad_justificacion
                },
                aceptabilidad={
                    "grado": analisis.aceptabilidad_grado.value,
                    "detalle": analisis.aceptabilidad_detalle.model_dump(),
                    "justificacion": analisis.aceptabilidad_justificacion
                },
                cumple_criterios_criticos=analisis.cumple_criterios_criticos,
                criterios_incumplidos=analisis.criterios_criticos_incumplidos,
                ventajas=vent_desv.ventajas,
                desventajas=vent_desv.desventajas
            )
        )

    return resultados_afa


# ============================================================================
# HELPERS DE SERIALIZACIÓN
# ============================================================================

def _serializar_problema(problema: ProblemaEntity) -> dict:
    if not problema:
        return None
    return {
        "efectos_adversos": problema.efectos_adversos,
        "causas": problema.causas,
        "tarea": f"{problema.tarea_que} {problema.tarea_ambito} {problema.tarea_cuando}",
        "proposito": problema.proposito,
        "enunciado": problema.enunciado_problema
    }


def _serializar_factores(estudio: EstudioEEMEntity) -> dict:
    return {
        "criterios_criticos": [c.texto for c in estudio.criterios if c.es_critico],
        "criterios_deseables": [c.texto for c in estudio.criterios if not c.es_critico],
        "hechos": [h.texto for h in estudio.hechos],
        "hipotesis": [h.texto for h in estudio.hipotesis],
        "definiciones": [{d.termino: d.definicion} for d in estudio.definiciones]
    }


def _serializar_soluciones(soluciones: List[SolucionEntity]) -> List[dict]:
    return [
        {
            "id": s.id,
            "descripcion": s.descripcion,
            "descartada": s.descartada
        }
        for s in soluciones
    ]


def _serializar_analisis_afa(analisis_list: List[AnalisisAFAEntity]) -> List[dict]:
    return [
        {
            "solucion_id": a.solucion_id,
            "adecuabilidad": a.adecuabilidad_grado.value,
            "factibilidad": a.factibilidad_grado.value,
            "aceptabilidad": a.aceptabilidad_grado.value
        }
        for a in analisis_list
    ]


def _serializar_consideraciones(consideraciones: ConsideracionesEntity) -> dict:
    if not consideraciones:
        return None
    return {
        "comparacion": consideraciones.comparacion_sintetica,
        "orden_preferencia": consideraciones.soluciones_recomendadas_orden
    }


def _serializar_conclusion(conclusion: ConclusionEntity) -> dict:
    if not conclusion:
        return None
    return {
        "texto": conclusion.texto_conclusion,
        "solucion_recomendada_id": conclusion.solucion_recomendada_id
    }


def _serializar_acciones(acciones: List[AccionEntity]) -> List[dict]:
    return [
        {
            "destinatario": a.destinatario,
            "texto": a.texto,
            "orden": a.orden
        }
        for a in acciones
    ]


def _serializar_criterios(criterios: List[CriterioEntity], criticos: bool) -> List[dict]:
    return [
        {"texto": c.texto, "justificacion": c.justificacion}
        for c in criterios
        if c.es_critico == criticos
    ]


def _serializar_hechos(hechos: List[HechoEntity]) -> List[dict]:
    return [{"texto": h.texto, "fuente": h.fuente} for h in hechos]


def _serializar_hipotesis(hipotesis: List[HipotesisEntity]) -> List[dict]:
    return [{"texto": h.texto, "impacto_si_falla": h.impacto_si_falla} for h in hipotesis]


def _serializar_definiciones(definiciones: List[DefinicionEntity]) -> List[dict]:
    return [{"termino": d.termino, "definicion": d.definicion} for d in definiciones]


def _obtener_progreso(estudio: EstudioEEMEntity) -> dict:
    # Simplificado, debería usar WorkflowEEM
    return {
        "porcentaje_completado": 0.0,
        "fase_actual": "inicio",
        "siguiente_paso": "Definir el PROBLEMA"
    }
