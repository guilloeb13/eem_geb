"""
Lógica doctrinaria para gestión de FACTORES RELACIONADOS CON EL PROBLEMA (Párrafo B).
Maneja: Criterios (Críticos/Deseables), Hechos, Hipótesis, Definiciones
"""
from typing import List, Dict, Optional
from core.models import Factores, Criterio, Hecho, Hipotesis, Definicion, Problema
from core.validation import ValidacionDoctrinaria


class FactorsLogic:
    """
    Gestiona los factores relacionados con el problema según doctrina E.E.M.
    """

    # ========================================================================
    # CRITERIOS
    # ========================================================================

    @staticmethod
    def crear_criterio(
        texto: str,
        es_critico: bool = True,
        justificacion: Optional[str] = None
    ) -> Criterio:
        """
        Crea un criterio (crítico o deseable) validando su formulación.
        """
        criterio = Criterio(
            texto=texto.strip(),
            es_critico=es_critico,
            justificacion=justificacion
        )

        # Validar según doctrina
        validacion = ValidacionDoctrinaria.validar_criterio(criterio)
        if not validacion["valido"]:
            raise ValueError(f"Criterio inválido: {', '.join(validacion['errores'])}")

        return criterio

    @staticmethod
    def sugerir_criterios_desde_problema(
        problema: Problema,
        directriz: Optional[str] = None
    ) -> Dict[str, List[str]]:
        """
        Sugiere criterios críticos y deseables basados en el problema y la directriz.

        Esta es una versión simplificada. Debe ser mejorada con IA.
        """
        criterios_criticos = []
        criterios_deseables = []

        # Criterios críticos derivados del CUÁNDO (plazo)
        if problema.tarea_cuando:
            criterios_criticos.append(
                f"La solución debe estar implementada {problema.tarea_cuando}"
            )

        # Criterios críticos derivados del QUÉ y DÓNDE
        criterios_criticos.append(
            f"La solución debe {problema.tarea_que.lower()} en {problema.tarea_ambito}"
        )

        # Si hay directriz, extraer criterios de ella
        if directriz:
            criterios_criticos.append(
                "La solución debe cumplir con la directriz del comandante"
            )

        # Criterios deseables genéricos
        criterios_deseables.extend([
            "La solución debería ser económicamente viable",
            "La solución debería minimizar el uso de recursos",
            "Se prefiere una solución que pueda implementarse gradualmente"
        ])

        return {
            "criterios_criticos": criterios_criticos,
            "criterios_deseables": criterios_deseables
        }

    @staticmethod
    def validar_criterios_no_contradictorios(criterios: List[Criterio]) -> Dict[str, any]:
        """
        Verifica que los criterios no sean contradictorios entre sí.
        """
        # Análisis simple de contradicciones
        errores = []

        textos = [c.texto.lower() for c in criterios]

        # Buscar palabras opuestas
        oposiciones = [
            ('rápido', 'lento'),
            ('máximo', 'mínimo'),
            ('incrementar', 'reducir'),
            ('aumentar', 'disminuir')
        ]

        for palabra1, palabra2 in oposiciones:
            if any(palabra1 in t for t in textos) and any(palabra2 in t for t in textos):
                errores.append(
                    f"Posible contradicción: hay criterios con '{palabra1}' y '{palabra2}'"
                )

        return {
            "valido": len(errores) == 0,
            "errores": errores
        }

    # ========================================================================
    # HECHOS
    # ========================================================================

    @staticmethod
    def crear_hecho(
        texto: str,
        fuente: Optional[str] = None,
        verificado: bool = False
    ) -> Hecho:
        """
        Crea un hecho comprobable.
        """
        if not texto or len(texto.strip()) < 5:
            raise ValueError("El hecho debe ser específico y claro")

        return Hecho(
            texto=texto.strip(),
            fuente=fuente,
            verificado=verificado
        )

    @staticmethod
    def sugerir_hechos_relevantes(problema: Problema) -> List[str]:
        """
        Sugiere hechos relevantes basados en el problema.

        Esta es una versión simplificada. Debe ser mejorada con IA.
        """
        hechos_sugeridos = []

        # Hechos relacionados con el ámbito
        if problema.tarea_ambito:
            hechos_sugeridos.append(
                f"El ámbito de aplicación es: {problema.tarea_ambito}"
            )

        # Hechos relacionados con plazos
        if problema.tarea_cuando:
            hechos_sugeridos.append(
                f"El plazo establecido es: {problema.tarea_cuando}"
            )

        # Hechos genéricos que siempre son útiles
        hechos_sugeridos.extend([
            "Se cuenta con el personal actual de la organización",
            "Existen recursos presupuestarios asignados para el año en curso"
        ])

        return hechos_sugeridos

    # ========================================================================
    # HIPÓTESIS
    # ========================================================================

    @staticmethod
    def crear_hipotesis(
        texto: str,
        impacto_si_falla: Optional[str] = None
    ) -> Hipotesis:
        """
        Crea una hipótesis en futuro del indicativo.
        """
        hipotesis = Hipotesis(
            texto=texto.strip(),
            fue_confirmada=None,  # Aún no se sabe
            impacto_si_falla=impacto_si_falla
        )

        # Validar según doctrina
        validacion = ValidacionDoctrinaria.validar_hipotesis(hipotesis)
        if not validacion["valido"]:
            raise ValueError(f"Hipótesis inválida: {', '.join(validacion['errores'])}")

        return hipotesis

    @staticmethod
    def confirmar_hipotesis(hipotesis: Hipotesis, confirmada: bool) -> Hipotesis:
        """
        Marca una hipótesis como confirmada o no confirmada.
        """
        hipotesis.fue_confirmada = confirmada
        return hipotesis

    @staticmethod
    def analizar_fragilidad_hipotesis(hipotesis_list: List[Hipotesis]) -> Dict[str, any]:
        """
        Analiza cuántas hipótesis hay y cuántas están sin confirmar.
        Advierte si la solución puede ser frágil.
        """
        total = len(hipotesis_list)
        confirmadas = sum(1 for h in hipotesis_list if h.fue_confirmada is True)
        sin_confirmar = total - confirmadas

        validacion = ValidacionDoctrinaria.validar_numero_hipotesis(total, confirmadas)

        return {
            "total_hipotesis": total,
            "confirmadas": confirmadas,
            "sin_confirmar": sin_confirmar,
            "fragilidad_alta": sin_confirmar > 3,
            "advertencias": validacion["advertencias"]
        }

    # ========================================================================
    # DEFINICIONES
    # ========================================================================

    @staticmethod
    def crear_definicion(
        termino: str,
        definicion: str,
        fuente: Optional[str] = None
    ) -> Definicion:
        """
        Crea una definición técnica necesaria para el estudio.
        """
        if not termino or not definicion:
            raise ValueError("Tanto el término como la definición son obligatorios")

        return Definicion(
            termino=termino.strip(),
            definicion=definicion.strip(),
            fuente=fuente
        )

    @staticmethod
    def sugerir_definiciones_necesarias(problema: Problema, directriz: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Sugiere términos que podrían necesitar definición.

        Esta es una versión simplificada. Debe ser mejorada con IA.
        """
        definiciones_sugeridas = []

        # Buscar términos técnicos comunes en el problema
        texto_completo = f"{problema.enunciado_problema} {problema.efectos_adversos} {problema.causas}"

        terminos_tecnicos_comunes = [
            'sistema', 'proceso', 'capacidad', 'doctrina', 'procedimiento',
            'protocolo', 'estándar', 'metodología', 'framework'
        ]

        for termino in terminos_tecnicos_comunes:
            if termino in texto_completo.lower():
                definiciones_sugeridas.append({
                    "termino": termino.capitalize(),
                    "sugerencia": f"Definir qué se entiende por '{termino}' en este contexto"
                })

        return definiciones_sugeridas

    # ========================================================================
    # GESTIÓN INTEGRAL DE FACTORES
    # ========================================================================

    @staticmethod
    def construir_factores(
        criterios_criticos: List[Criterio] = None,
        criterios_deseables: List[Criterio] = None,
        hechos: List[Hecho] = None,
        hipotesis: List[Hipotesis] = None,
        definiciones: List[Definicion] = None
    ) -> Factores:
        """
        Construye el objeto Factores completo.
        """
        return Factores(
            criterios_criticos=criterios_criticos or [],
            criterios_deseables=criterios_deseables or [],
            hechos=hechos or [],
            hipotesis=hipotesis or [],
            definiciones=definiciones or []
        )

    @staticmethod
    def validar_factores_completos(factores: Factores) -> Dict[str, any]:
        """
        Valida que los factores estén completos para proceder a generar soluciones.
        """
        errores = []
        advertencias = []

        # Debe haber al menos un criterio crítico
        if not factores.criterios_criticos:
            errores.append("Debe definir al menos un CRITERIO CRÍTICO")

        # Debe haber al menos un hecho
        if not factores.hechos:
            advertencias.append("No hay HECHOS definidos. Considere agregar hechos relevantes")

        # Advertir sobre exceso de hipótesis
        if len(factores.hipotesis) > 5:
            advertencias.append(
                f"Hay {len(factores.hipotesis)} hipótesis. " +
                "Muchas hipótesis pueden hacer frágil la solución"
            )

        # Validar cada criterio
        for i, criterio in enumerate(factores.criterios_criticos + factores.criterios_deseables):
            val = ValidacionDoctrinaria.validar_criterio(criterio)
            if not val["valido"]:
                errores.append(f"Criterio {i+1}: {', '.join(val['errores'])}")

        # Validar cada hipótesis
        for i, hip in enumerate(factores.hipotesis):
            val = ValidacionDoctrinaria.validar_hipotesis(hip)
            if not val["valido"]:
                errores.append(f"Hipótesis {i+1}: {', '.join(val['errores'])}")

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }
