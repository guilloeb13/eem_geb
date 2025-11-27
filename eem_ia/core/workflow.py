"""
Máquina de estados del Estudio de Estado Mayor.
Define el flujo de trabajo y transiciones entre estados.
"""
from enum import Enum
from typing import Optional, List
from core.models import EstudioEEM, EstadoEstudio


class FaseEEM(str, Enum):
    """Fases del proceso de elaboración del E.E.M."""
    INICIO = "inicio"
    PROBLEMA = "problema"
    FACTORES = "factores"
    SOLUCIONES = "soluciones"
    ANALISIS_AFA = "analisis_afa"
    CONSIDERACIONES = "consideraciones"
    CONCLUSION = "conclusion"
    ACCIONES = "acciones"
    DOCUMENTO = "documento"
    FINALIZADO = "finalizado"


class WorkflowEEM:
    """
    Máquina de estados que gestiona el flujo de trabajo del E.E.M.
    """

    # Define las transiciones válidas entre fases
    TRANSICIONES_VALIDAS = {
        FaseEEM.INICIO: [FaseEEM.PROBLEMA],
        FaseEEM.PROBLEMA: [FaseEEM.FACTORES, FaseEEM.INICIO],
        FaseEEM.FACTORES: [FaseEEM.SOLUCIONES, FaseEEM.PROBLEMA],
        FaseEEM.SOLUCIONES: [FaseEEM.ANALISIS_AFA, FaseEEM.FACTORES],
        FaseEEM.ANALISIS_AFA: [FaseEEM.CONSIDERACIONES, FaseEEM.SOLUCIONES],
        FaseEEM.CONSIDERACIONES: [FaseEEM.CONCLUSION, FaseEEM.ANALISIS_AFA],
        FaseEEM.CONCLUSION: [FaseEEM.ACCIONES, FaseEEM.CONSIDERACIONES],
        FaseEEM.ACCIONES: [FaseEEM.DOCUMENTO, FaseEEM.CONCLUSION],
        FaseEEM.DOCUMENTO: [FaseEEM.FINALIZADO, FaseEEM.ACCIONES],
        FaseEEM.FINALIZADO: []
    }

    def __init__(self, estudio: EstudioEEM):
        self.estudio = estudio
        self.fase_actual = self._determinar_fase_actual()

    def _determinar_fase_actual(self) -> FaseEEM:
        """
        Determina la fase actual del estudio basándose en su completitud.
        """
        if not self.estudio.problema:
            return FaseEEM.INICIO

        if not self.estudio.factores.criterios_criticos:
            return FaseEEM.PROBLEMA

        if not self.estudio.soluciones:
            return FaseEEM.FACTORES

        if not self.estudio.analisis_afa:
            return FaseEEM.SOLUCIONES

        if not self.estudio.consideraciones:
            return FaseEEM.ANALISIS_AFA

        if not self.estudio.conclusion:
            return FaseEEM.CONSIDERACIONES

        if not self.estudio.acciones_recomendadas or not self.estudio.acciones_recomendadas.acciones:
            return FaseEEM.CONCLUSION

        # Si todo está completo
        if self.estudio.estado == EstadoEstudio.LISTO_PARA_FIRMA or \
           self.estudio.estado == EstadoEstudio.FIRMADO:
            return FaseEEM.FINALIZADO

        return FaseEEM.DOCUMENTO

    def puede_avanzar_a(self, fase_destino: FaseEEM) -> bool:
        """
        Verifica si se puede avanzar a la fase destino desde la fase actual.
        """
        return fase_destino in self.TRANSICIONES_VALIDAS.get(self.fase_actual, [])

    def avanzar_a(self, fase_destino: FaseEEM) -> bool:
        """
        Intenta avanzar a la fase destino.
        Retorna True si fue exitoso, False si no es una transición válida.
        """
        if self.puede_avanzar_a(fase_destino):
            self.fase_actual = fase_destino
            return True
        return False

    def validar_completitud_fase(self) -> dict:
        """
        Valida si la fase actual está completa para avanzar.
        Retorna dict con {completo: bool, errores: List[str], siguiente_fase: FaseEEM}
        """
        errores = []
        siguiente_fase = None

        if self.fase_actual == FaseEEM.INICIO:
            errores.append("Debe iniciar definiendo el PROBLEMA")
            siguiente_fase = FaseEEM.PROBLEMA

        elif self.fase_actual == FaseEEM.PROBLEMA:
            if not self.estudio.problema:
                errores.append("El PROBLEMA no está definido")
            else:
                if not self.estudio.problema.enunciado_problema:
                    errores.append("Falta construir el enunciado del problema")
            siguiente_fase = FaseEEM.FACTORES

        elif self.fase_actual == FaseEEM.FACTORES:
            if not self.estudio.factores.criterios_criticos:
                errores.append("Debe definir al menos un CRITERIO CRÍTICO")
            if not self.estudio.factores.hechos:
                errores.append("Debe definir al menos un HECHO relevante")
            siguiente_fase = FaseEEM.SOLUCIONES

        elif self.fase_actual == FaseEEM.SOLUCIONES:
            if not self.estudio.soluciones:
                errores.append("Debe generar al menos 2 POSIBLES SOLUCIONES")
            elif len([s for s in self.estudio.soluciones if not s.descartada]) < 2:
                errores.append("Debe tener al menos 2 soluciones NO descartadas para comparar")
            siguiente_fase = FaseEEM.ANALISIS_AFA

        elif self.fase_actual == FaseEEM.ANALISIS_AFA:
            soluciones_activas = [s for s in self.estudio.soluciones if not s.descartada]
            if len(self.estudio.analisis_afa) < len(soluciones_activas):
                errores.append("Falta completar el ANÁLISIS AFA de todas las soluciones")
            siguiente_fase = FaseEEM.CONSIDERACIONES

        elif self.fase_actual == FaseEEM.CONSIDERACIONES:
            if not self.estudio.consideraciones:
                errores.append("Faltan las CONSIDERACIONES y comparación de soluciones")
            siguiente_fase = FaseEEM.CONCLUSION

        elif self.fase_actual == FaseEEM.CONCLUSION:
            if not self.estudio.conclusion:
                errores.append("Falta la CONCLUSIÓN")
            siguiente_fase = FaseEEM.ACCIONES

        elif self.fase_actual == FaseEEM.ACCIONES:
            if not self.estudio.acciones_recomendadas or not self.estudio.acciones_recomendadas.acciones:
                errores.append("Faltan las ACCIONES RECOMENDADAS")
            siguiente_fase = FaseEEM.DOCUMENTO

        elif self.fase_actual == FaseEEM.DOCUMENTO:
            validacion_estudio = self.estudio.validar_completitud()
            if not validacion_estudio["completo"]:
                errores.extend(validacion_estudio["errores"])
            siguiente_fase = FaseEEM.FINALIZADO

        return {
            "completo": len(errores) == 0,
            "errores": errores,
            "fase_actual": self.fase_actual,
            "siguiente_fase": siguiente_fase
        }

    def obtener_progreso(self) -> dict:
        """
        Retorna el progreso del estudio como porcentaje y fases completadas.
        """
        fases_totales = len(FaseEEM) - 1  # -1 porque FINALIZADO no cuenta
        peso_por_fase = 100 / fases_totales

        fases_completadas = []
        porcentaje = 0

        # Mapeo de fases a condiciones
        if self.estudio.problema and self.estudio.problema.enunciado_problema:
            fases_completadas.append(FaseEEM.PROBLEMA)
            porcentaje += peso_por_fase

        if self.estudio.factores.criterios_criticos and self.estudio.factores.hechos:
            fases_completadas.append(FaseEEM.FACTORES)
            porcentaje += peso_por_fase

        if self.estudio.soluciones and len(self.estudio.soluciones) >= 2:
            fases_completadas.append(FaseEEM.SOLUCIONES)
            porcentaje += peso_por_fase

        if self.estudio.analisis_afa:
            fases_completadas.append(FaseEEM.ANALISIS_AFA)
            porcentaje += peso_por_fase

        if self.estudio.consideraciones:
            fases_completadas.append(FaseEEM.CONSIDERACIONES)
            porcentaje += peso_por_fase

        if self.estudio.conclusion:
            fases_completadas.append(FaseEEM.CONCLUSION)
            porcentaje += peso_por_fase

        if self.estudio.acciones_recomendadas and self.estudio.acciones_recomendadas.acciones:
            fases_completadas.append(FaseEEM.ACCIONES)
            porcentaje += peso_por_fase

        if self.estudio.estado == EstadoEstudio.LISTO_PARA_FIRMA or \
           self.estudio.estado == EstadoEstudio.FIRMADO:
            fases_completadas.append(FaseEEM.DOCUMENTO)
            porcentaje = 100

        return {
            "porcentaje_completado": round(porcentaje, 1),
            "fases_completadas": [f.value for f in fases_completadas],
            "fase_actual": self.fase_actual.value,
            "total_fases": fases_totales
        }

    def obtener_siguiente_paso(self) -> str:
        """
        Retorna una descripción del siguiente paso a realizar.
        """
        validacion = self.validar_completitud_fase()

        if validacion["completo"] and validacion["siguiente_fase"]:
            siguiente = validacion["siguiente_fase"]
            mensajes = {
                FaseEEM.PROBLEMA: "Definir el PROBLEMA del estudio",
                FaseEEM.FACTORES: "Definir FACTORES (criterios, hechos, hipótesis, definiciones)",
                FaseEEM.SOLUCIONES: "Generar POSIBLES SOLUCIONES",
                FaseEEM.ANALISIS_AFA: "Realizar ANÁLISIS AFA de las soluciones",
                FaseEEM.CONSIDERACIONES: "Elaborar CONSIDERACIONES y comparar soluciones",
                FaseEEM.CONCLUSION: "Redactar la CONCLUSIÓN",
                FaseEEM.ACCIONES: "Definir ACCIONES RECOMENDADAS",
                FaseEEM.DOCUMENTO: "Generar documento final del E.E.M.",
                FaseEEM.FINALIZADO: "Estudio completado"
            }
            return mensajes.get(siguiente, "Continuar con el estudio")
        else:
            return f"Completar la fase actual: {', '.join(validacion['errores'])}"
