"""
Lógica doctrinaria para identificación y construcción del PROBLEMA (Párrafo A).
Implementa el proceso: Efectos → Causas → Tarea (Qué/Dónde/Cuándo) → Propósito
"""
from typing import Dict, List, Optional
from core.models import Problema
from core.validation import ValidacionDoctrinaria


class ProblemLogic:
    """
    Gestiona la construcción del Problema según la doctrina del E.E.M.
    Fórmula: PROBLEMA = TAREA, a fin de PROPÓSITO
    """

    @staticmethod
    def construir_problema(
        efectos_adversos: str,
        causas: str,
        tarea_que: str,
        tarea_ambito: str,
        tarea_cuando: str,
        proposito: str
    ) -> Problema:
        """
        Construye un objeto Problema y genera su enunciado.
        """
        problema = Problema(
            efectos_adversos=efectos_adversos.strip(),
            causas=causas.strip(),
            tarea_que=tarea_que.strip(),
            tarea_ambito=tarea_ambito.strip(),
            tarea_cuando=tarea_cuando.strip(),
            proposito=proposito.strip()
        )

        # Construir enunciado según fórmula doctrinaria
        problema.construir_enunciado()

        return problema

    @staticmethod
    def validar_problema(problema: Problema) -> Dict[str, any]:
        """
        Valida que el problema cumpla con las reglas doctrinarias.
        """
        return ValidacionDoctrinaria.validar_problema(problema)

    @staticmethod
    def extraer_componentes_tarea(tarea_completa: str) -> Dict[str, str]:
        """
        Intenta extraer QUÉ, DÓNDE y CUÁNDO de una tarea completa.
        Útil cuando el usuario proporciona la tarea de forma integrada.
        """
        # Patrones comunes
        palabras_tiempo = ['durante', 'en', 'antes de', 'después de', 'para', 'hasta']
        palabras_lugar = ['en', 'dentro de', 'en el', 'en la', 'desde', 'para']

        # Heurística simple: primera palabra es QUÉ (verbo infinitivo)
        partes = tarea_completa.strip().split()
        if not partes:
            return {"que": "", "donde": "", "cuando": ""}

        # Buscar el verbo infinitivo al inicio
        que = partes[0]
        resto = " ".join(partes[1:])

        # Intentar separar DÓNDE y CUÁNDO (heurística)
        donde = ""
        cuando = ""

        # Buscar indicadores de tiempo
        for palabra in palabras_tiempo:
            if palabra in resto.lower():
                idx = resto.lower().find(palabra)
                cuando = resto[idx:].strip()
                donde = resto[:idx].strip()
                break

        if not cuando and not donde:
            # Si no se encontró separación clara, todo es DÓNDE
            donde = resto

        return {
            "que": que,
            "donde": donde if donde else "ámbito a especificar",
            "cuando": cuando if cuando else "plazo a especificar"
        }

    @staticmethod
    def sugerir_proposito_desde_tarea(tarea_que: str, directriz: Optional[str] = None) -> str:
        """
        Sugiere un propósito basado en la tarea y la directriz (si existe).
        Esta función puede ser mejorada con IA.
        """
        # Mapeo simple de verbos de tarea a propósitos comunes
        mapeo_propositos = {
            'desarrollar': 'mejorar las capacidades operativas',
            'implementar': 'optimizar los procesos',
            'crear': 'satisfacer los requerimientos',
            'diseñar': 'cumplir con las directrices',
            'mejorar': 'incrementar la eficiencia',
            'optimizar': 'maximizar el rendimiento',
            'actualizar': 'mantener la vigencia',
            'establecer': 'garantizar la estandarización',
            'analizar': 'fundamentar decisiones',
            'evaluar': 'identificar mejoras'
        }

        primera_palabra = tarea_que.strip().split()[0].lower()

        # Buscar en el mapeo
        for verbo, proposito in mapeo_propositos.items():
            if primera_palabra.startswith(verbo):
                if directriz:
                    return f"{proposito} según lo establecido en la directriz"
                return proposito

        # Propósito genérico
        return "cumplir con los objetivos establecidos"

    @staticmethod
    def analizar_situacion_incomoda(
        situacion: str,
        directriz: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Analiza una "situación incómoda" y extrae componentes preliminares.

        Retorna un diccionario con claves preliminares para guiar al usuario:
        - efectos_adversos_sugeridos
        - causas_sugeridas
        - tarea_sugerida
        - proposito_sugerido

        NOTA: Esta es una versión simplificada. Debe ser mejorada con IA.
        """
        # Análisis heurístico básico
        resultado = {
            "efectos_adversos_sugeridos": "",
            "causas_sugeridas": "",
            "tarea_sugerida": "",
            "proposito_sugerido": ""
        }

        # Detectar palabras clave de efectos adversos
        palabras_efectos = ['problema', 'deficiencia', 'falta', 'carencia', 'insuficiencia']
        palabras_causas = ['debido a', 'porque', 'a causa de', 'por falta de']

        situacion_lower = situacion.lower()

        # Efectos adversos (muy básico)
        if any(palabra in situacion_lower for palabra in palabras_efectos):
            resultado["efectos_adversos_sugeridos"] = (
                "Se identifican deficiencias en el proceso actual"
            )

        # Causas (muy básico)
        if any(causa in situacion_lower for causa in palabras_causas):
            resultado["causas_sugeridas"] = (
                "Las causas requieren análisis detallado de la situación"
            )

        # Tarea y propósito (requiere IA para hacerlo bien)
        if directriz:
            resultado["tarea_sugerida"] = "Desarrollar [completar según directriz]"
            resultado["proposito_sugerido"] = "cumplir con la directriz del comandante"
        else:
            resultado["tarea_sugerida"] = "Resolver [especificar qué]"
            resultado["proposito_sugerido"] = "mejorar la situación actual"

        return resultado

    @staticmethod
    def reformular_problema(
        problema_actual: Problema,
        nuevos_datos: Dict[str, str]
    ) -> Problema:
        """
        Permite reformular el problema cuando cambian las premisas.
        Según doctrina, el problema puede reformularse durante el estudio.
        """
        # Actualizar solo los campos proporcionados
        datos_actualizados = {
            "efectos_adversos": nuevos_datos.get("efectos_adversos", problema_actual.efectos_adversos),
            "causas": nuevos_datos.get("causas", problema_actual.causas),
            "tarea_que": nuevos_datos.get("tarea_que", problema_actual.tarea_que),
            "tarea_ambito": nuevos_datos.get("tarea_ambito", problema_actual.tarea_ambito),
            "tarea_cuando": nuevos_datos.get("tarea_cuando", problema_actual.tarea_cuando),
            "proposito": nuevos_datos.get("proposito", problema_actual.proposito)
        }

        # Construir nuevo problema
        problema_reformulado = ProblemLogic.construir_problema(**datos_actualizados)

        return problema_reformulado

    @staticmethod
    def explicar_formula_problema() -> str:
        """
        Retorna una explicación de la fórmula del problema según doctrina.
        """
        return """
        FÓRMULA DEL PROBLEMA (según Manual E.E.M.):

        PROBLEMA = TAREA, a fin de PROPÓSITO

        Donde:
        - TAREA = QUÉ + DÓNDE/QUIÉN + CUÁNDO
          * QUÉ: Verbo en infinitivo que indica la acción
          * DÓNDE/QUIÉN: Ámbito o destinatarios
          * CUÁNDO: Plazo o tiempo

        - PROPÓSITO: PARA QUÉ se debe hacer

        Ejemplo:
        "Desarrollar un sistema de gestión de inventario en el Comando Logístico
        antes del 31 de diciembre, a fin de optimizar el control de recursos materiales."

        Proceso de identificación:
        1. ¿Qué está errado? → EFECTOS ADVERSOS
        2. ¿Por qué está errado? → CAUSAS
        3. ¿Qué/dónde/cuándo se debe hacer? → TAREA
        4. ¿Para qué se debe hacer? → PROPÓSITO
        """
