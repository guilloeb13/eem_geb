"""
Reglas de validación doctrinaria para el E.E.M.
Implementa las reglas del Manual de Estudio de Estado Mayor.
"""
import re
from typing import List, Dict, Tuple
from core.models import (
    Problema, Criterio, Hipotesis, Solucion,
    AnalisisAFA, GradoAdecuabilidad, GradoFactibilidad
)


class ValidacionDoctrinaria:
    """
    Valida que los elementos del E.E.M. cumplan con las reglas doctrinarias.
    """

    # Verbos en infinitivo comunes (español)
    VERBOS_INFINITIVO_AR = [
        'desarrollar', 'implementar', 'crear', 'elaborar', 'diseñar',
        'mejorar', 'optimizar', 'actualizar', 'establecer', 'definir',
        'analizar', 'evaluar', 'identificar', 'proponer', 'planificar'
    ]

    VERBOS_INFINITIVO_ER = [
        'establecer', 'proponer', 'comprender', 'conocer', 'obtener',
        'mantener', 'sostener', 'resolver', 'ofrecer'
    ]

    VERBOS_INFINITIVO_IR = [
        'definir', 'construir', 'conducir', 'cumplir', 'decidir',
        'dirigir', 'incluir', 'producir', 'reducir'
    ]

    @staticmethod
    def validar_verbo_infinitivo(texto: str) -> Tuple[bool, str]:
        """
        Valida que un texto comience con verbo en infinitivo.
        Retorna (es_valido, mensaje_error)
        """
        if not texto or not texto.strip():
            return False, "El texto no puede estar vacío"

        primera_palabra = texto.strip().split()[0].lower()

        # Verificar terminaciones -ar, -er, -ir
        if primera_palabra.endswith(('ar', 'er', 'ir')):
            return True, ""

        return False, f"Debe comenzar con verbo en infinitivo (ar/er/ir). Palabra actual: '{primera_palabra}'"

    @staticmethod
    def validar_problema(problema: Problema) -> Dict[str, any]:
        """
        Valida que el Problema esté correctamente formulado según doctrina.
        """
        errores = []
        advertencias = []

        # Validar que tarea_que comience con verbo infinitivo
        es_valido, mensaje = ValidacionDoctrinaria.validar_verbo_infinitivo(problema.tarea_que)
        if not es_valido:
            errores.append(f"TAREA (QUÉ): {mensaje}")

        # Validar completitud de componentes
        if not problema.tarea_ambito or len(problema.tarea_ambito.strip()) < 5:
            advertencias.append("TAREA (DÓNDE): El ámbito parece muy breve. Sea más específico.")

        if not problema.tarea_cuando or len(problema.tarea_cuando.strip()) < 3:
            advertencias.append("TAREA (CUÁNDO): El tiempo no está claramente especificado.")

        # Validar que el propósito sea claro
        if not problema.proposito or len(problema.proposito.strip()) < 10:
            errores.append("PROPÓSITO: Debe ser claro y específico (mínimo 10 caracteres)")

        # Validar que efectos adversos y causas estén definidos
        if not problema.efectos_adversos or len(problema.efectos_adversos.strip()) < 10:
            advertencias.append("EFECTOS ADVERSOS: Describa claramente qué está errado")

        if not problema.causas or len(problema.causas.strip()) < 10:
            advertencias.append("CAUSAS: Explique por qué está errado")

        # Validar que el enunciado esté construido
        if not problema.enunciado_problema:
            errores.append("ENUNCIADO: Debe construir el enunciado del problema")

        # Validar claridad, concisión, precisión (reglas generales)
        if len(problema.enunciado_problema) > 500:
            advertencias.append("El enunciado del problema es muy extenso. Sea más conciso.")

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }

    @staticmethod
    def validar_criterio(criterio: Criterio) -> Dict[str, any]:
        """
        Valida que un criterio esté correctamente formulado.
        """
        errores = []
        advertencias = []

        # Criterios críticos deben usar verbos mandatorios
        if criterio.es_critico:
            verbos_mandatorios = ['debe', 'deberá', 'tiene que', 'es necesario', 'es obligatorio']
            if not any(verbo in criterio.texto.lower() for verbo in verbos_mandatorios):
                advertencias.append(
                    "Los criterios CRÍTICOS deben usar verbos mandatorios (debe, deberá, es necesario...)"
                )

        # Criterios deseables deben usar verbos flexibles
        if not criterio.es_critico:
            verbos_flexibles = ['debería', 'sería deseable', 'se prefiere', 'es conveniente', 'podría']
            if not any(verbo in criterio.texto.lower() for verbo in verbos_flexibles):
                advertencias.append(
                    "Los criterios DESEABLES deben usar verbos flexibles (debería, se prefiere, es conveniente...)"
                )

        # Validar longitud mínima
        if len(criterio.texto.strip()) < 10:
            errores.append("El criterio debe ser más específico (mínimo 10 caracteres)")

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }

    @staticmethod
    def validar_hipotesis(hipotesis: Hipotesis) -> Dict[str, any]:
        """
        Valida que una hipótesis esté en futuro del indicativo.
        """
        errores = []
        advertencias = []

        # Verificar verbos en futuro del indicativo
        verbos_futuro = [
            'será', 'serán', 'estará', 'estarán', 'podrá', 'podrán',
            'habrá', 'habrán', 'tendrá', 'tendrán', 'permitirá', 'permitirán',
            'proporcionará', 'proporcionarán', 'facilitará', 'facilitarán'
        ]

        if not any(verbo in hipotesis.texto.lower() for verbo in verbos_futuro):
            errores.append(
                "La hipótesis debe estar en futuro del indicativo (será, estará, podrá, habrá...)"
            )

        # Advertir si hay muchas hipótesis sin confirmar (esto se valida a nivel de estudio)
        if hipotesis.fue_confirmada is False:
            advertencias.append(
                "Esta hipótesis NO fue confirmada. La solución podría ser frágil."
            )

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }

    @staticmethod
    def validar_solucion(solucion: Solucion) -> Dict[str, any]:
        """
        Valida que una solución esté correctamente formulada.
        """
        errores = []
        advertencias = []

        # Validar que QUÉ comience con verbo infinitivo
        es_valido, mensaje = ValidacionDoctrinaria.validar_verbo_infinitivo(solucion.que)
        if not es_valido:
            errores.append(f"QUÉ: {mensaje}")

        # Validar que DÓNDE esté especificado
        if not solucion.donde or len(solucion.donde.strip()) < 3:
            advertencias.append("DÓNDE: El ámbito debe estar claramente especificado")

        # Validar que CUÁNDO esté especificado
        if not solucion.cuando or len(solucion.cuando.strip()) < 3:
            advertencias.append("CUÁNDO: El plazo debe estar claramente especificado")

        # Si es combinada, debe tener componentes
        if solucion.es_combinada and not solucion.soluciones_componentes:
            errores.append("Una solución COMBINADA debe especificar sus componentes")

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }

    @staticmethod
    def validar_analisis_afa(analisis: AnalisisAFA, problema: Problema) -> Dict[str, any]:
        """
        Valida que el análisis AFA cumpla con las reglas doctrinarias.
        """
        errores = []
        advertencias = []

        # REGLA DOCTRINARIA: Si no hay AFINIDAD u OPORTUNIDAD → INADECUADA
        if "no" in analisis.adecuabilidad_detalle.afinidad.lower() and \
           analisis.adecuabilidad_grado != GradoAdecuabilidad.INADECUADA:
            errores.append(
                "Sin AFINIDAD (tarea y solución de distinta naturaleza) → debe ser INADECUADA"
            )

        if "no cumple" in analisis.adecuabilidad_detalle.oportunidad.lower() and \
           analisis.adecuabilidad_grado != GradoAdecuabilidad.INADECUADA:
            errores.append(
                "Sin OPORTUNIDAD (no cumple el CUÁNDO) → debe ser INADECUADA"
            )

        # REGLA DOCTRINARIA: Si infringe criterio crítico → debe estar marcada como tal
        if not analisis.cumple_criterios_criticos:
            if analisis.adecuabilidad_grado == GradoAdecuabilidad.ADECUADA:
                errores.append(
                    "Si infringe criterios críticos, NO puede ser ADECUADA"
                )
            advertencias.append(
                "Esta solución infringe criterios críticos y debería ser descartada"
            )

        # Validar que las justificaciones no estén vacías
        if len(analisis.adecuabilidad_justificacion.strip()) < 20:
            advertencias.append("La justificación de ADECUABILIDAD es muy breve")

        if len(analisis.factibilidad_justificacion.strip()) < 20:
            advertencias.append("La justificación de FACTIBILIDAD es muy breve")

        if len(analisis.aceptabilidad_justificacion.strip()) < 20:
            advertencias.append("La justificación de ACEPTABILIDAD es muy breve")

        # Validar coherencia: si es NO FACTIBLE, difícilmente puede ser ACEPTABLE
        if analisis.factibilidad_grado == GradoFactibilidad.NO_FACTIBLE and \
           analisis.aceptabilidad_grado.value == "ACEPTABLE":
            advertencias.append(
                "Una solución NO FACTIBLE difícilmente puede ser ACEPTABLE. Revise el análisis."
            )

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }

    @staticmethod
    def validar_numero_soluciones(num_soluciones: int) -> Dict[str, any]:
        """
        Valida que haya un número adecuado de soluciones.
        """
        errores = []
        advertencias = []

        if num_soluciones < 2:
            errores.append(
                "Debe haber al menos 2 soluciones para poder compararlas (doctrina E.E.M.)"
            )
        elif num_soluciones > 6:
            advertencias.append(
                "Hay más de 6 soluciones. Considere agrupar o descartar las menos viables."
            )

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }

    @staticmethod
    def validar_numero_hipotesis(num_hipotesis: int, num_confirmadas: int) -> Dict[str, any]:
        """
        Valida el número de hipótesis y advierte si hay demasiadas sin confirmar.
        """
        errores = []
        advertencias = []

        if num_hipotesis > 5:
            advertencias.append(
                f"Hay {num_hipotesis} hipótesis. Muchas hipótesis hacen frágil la solución."
            )

        num_sin_confirmar = num_hipotesis - num_confirmadas
        if num_sin_confirmar > 3:
            advertencias.append(
                f"{num_sin_confirmar} hipótesis sin confirmar. " +
                "Considere definir soluciones alternas."
            )

        return {
            "valido": True,  # Las hipótesis no invalidan el estudio, pero advierten
            "errores": errores,
            "advertencias": advertencias
        }
