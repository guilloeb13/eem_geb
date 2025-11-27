"""
Lógica doctrinaria para la CONCLUSIÓN (Párrafo D).
Redacta la conclusión basada en la solución recomendada.
"""
from typing import List, Optional
from core.models import Conclusion, Solucion, Consideraciones, Hipotesis


class ConclusionLogic:
    """
    Gestiona la conclusión del E.E.M. según doctrina.
    """

    @staticmethod
    def generar_conclusion(
        solucion_recomendada: Solucion,
        consideraciones: Consideraciones,
        hipotesis_criticas: List[Hipotesis] = None,
        soluciones_alternas: List[Solucion] = None
    ) -> Conclusion:
        """
        Genera la conclusión del estudio basándose en la solución recomendada.

        La conclusión debe:
        - Transcribir la solución recomendada
        - Resumir brevemente por qué fue seleccionada
        - Si depende de hipótesis, incluir soluciones alternas
        """
        # Construir texto de conclusión
        texto_conclusion = DiscussionLogic._redactar_texto_conclusion(
            solucion_recomendada,
            consideraciones
        )

        # Determinar si hay soluciones alternas necesarias
        soluciones_alternas_ids = []
        condiciones_alternas = None

        if hipotesis_criticas and len(hipotesis_criticas) > 0:
            # Si hay hipótesis críticas no confirmadas, definir soluciones alternas
            hipotesis_sin_confirmar = [h for h in hipotesis_criticas if h.fue_confirmada is not True]

            if hipotesis_sin_confirmar and soluciones_alternas:
                soluciones_alternas_ids = [s.id for s in soluciones_alternas if s.id]

                # Construir texto de condiciones
                condiciones_alternas = DiscussionLogic._redactar_condiciones_alternas(
                    hipotesis_sin_confirmar,
                    soluciones_alternas
                )

        return Conclusion(
            solucion_recomendada_id=solucion_recomendada.id or 0,
            texto_conclusion=texto_conclusion,
            soluciones_alternas_ids=soluciones_alternas_ids,
            condiciones_soluciones_alternas=condiciones_alternas
        )

    @staticmethod
    def _redactar_texto_conclusion(
        solucion: Solucion,
        consideraciones: Consideraciones
    ) -> str:
        """
        Redacta el texto de la conclusión según doctrina.

        Formato:
        - Transcribir la solución recomendada (QUÉ/DÓNDE/CUÁNDO)
        - Breve justificación basada en consideraciones
        - NO reabrir todo el análisis AFA (eso ya está en Discusión)
        """
        texto = f"{solucion.descripcion}.\n\n"

        # Agregar justificación breve
        texto += "Esta solución fue seleccionada porque "

        if consideraciones and consideraciones.justificacion_orden:
            # Resumir la justificación (no copiarla completa)
            texto += "presenta la mejor relación adecuabilidad-factibilidad-aceptabilidad " \
                    "según el análisis comparativo realizado en la Discusión."
        else:
            texto += "cumple con los criterios críticos y es la más adecuada, " \
                    "factible y aceptable entre las alternativas analizadas."

        return texto

    @staticmethod
    def _redactar_condiciones_alternas(
        hipotesis_sin_confirmar: List[Hipotesis],
        soluciones_alternas: List[Solucion]
    ) -> str:
        """
        Redacta las condiciones bajo las cuales se activarían soluciones alternas.
        """
        texto = "En caso de que "

        if len(hipotesis_sin_confirmar) == 1:
            texto += f"la hipótesis '{hipotesis_sin_confirmar[0].texto}' no se confirme, "
        else:
            texto += "las hipótesis críticas no se confirmen, "

        if len(soluciones_alternas) == 1:
            texto += f"se recomienda la solución alterna: {soluciones_alternas[0].descripcion}."
        else:
            texto += "se recomiendan las siguientes soluciones alternas en orden de preferencia."

        return texto

    @staticmethod
    def validar_conclusion(conclusion: Conclusion) -> dict:
        """
        Valida que la conclusión esté correctamente formulada.
        """
        errores = []
        advertencias = []

        # Validar que tenga solución recomendada
        if not conclusion.solucion_recomendada_id:
            errores.append("La conclusión debe tener una solución recomendada")

        # Validar que el texto sea sustancial
        if not conclusion.texto_conclusion or len(conclusion.texto_conclusion.strip()) < 20:
            errores.append("El texto de la conclusión debe ser más sustancial")

        # Si hay condiciones alternas, debe haber soluciones alternas
        if conclusion.condiciones_soluciones_alternas and not conclusion.soluciones_alternas_ids:
            advertencias.append(
                "Hay condiciones para soluciones alternas pero no hay soluciones alternas definidas"
            )

        # Validar concisión (no debe ser demasiado larga)
        if len(conclusion.texto_conclusion) > 1000:
            advertencias.append(
                "La conclusión es muy extensa. Debe ser concisa y no reabrir el análisis AFA."
            )

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }


# Alias para mantener consistencia con otros módulos
ConclusionLogic._redactar_texto_conclusion = ConclusionLogic._redactar_texto_conclusion
ConclusionLogic._redactar_condiciones_alternas = ConclusionLogic._redactar_condiciones_alternas


# Corrección: el alias de clase es para DiscussionLogic
class DiscussionLogic:
    """Alias temporal para funciones privadas"""
    _redactar_texto_conclusion = ConclusionLogic._redactar_texto_conclusion
    _redactar_condiciones_alternas = ConclusionLogic._redactar_condiciones_alternas
