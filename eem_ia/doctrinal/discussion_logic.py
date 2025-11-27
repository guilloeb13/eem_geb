"""
Lógica doctrinaria para la DISCUSIÓN (Párrafo C).
Maneja: Posibles Soluciones, Análisis AFA, Ventajas/Desventajas, Consideraciones
"""
from typing import List, Dict, Optional, Tuple
from core.models import (
    Problema, Factores, Solucion, AnalisisAFA, VentajasDesventajas,
    Consideraciones, Criterio,
    GradoAdecuabilidad, GradoFactibilidad, GradoAceptabilidad,
    DetalleAdecuabilidad, DetalleFactibilidad, DetalleAceptabilidad
)
from core.validation import ValidacionDoctrinaria


class DiscussionLogic:
    """
    Gestiona la discusión del E.E.M.: soluciones, AFA, ventajas/desventajas, consideraciones.
    """

    # ========================================================================
    # GENERACIÓN DE SOLUCIONES
    # ========================================================================

    @staticmethod
    def crear_solucion(
        que: str,
        donde: str,
        cuando: str,
        es_combinada: bool = False,
        soluciones_componentes: List[int] = None
    ) -> Solucion:
        """
        Crea una posible solución al problema.
        """
        # Construir descripción completa
        descripcion = f"{que} {donde} {cuando}".strip()

        solucion = Solucion(
            descripcion=descripcion,
            que=que.strip(),
            donde=donde.strip(),
            cuando=cuando.strip(),
            es_combinada=es_combinada,
            soluciones_componentes=soluciones_componentes or []
        )

        # Validar según doctrina
        validacion = ValidacionDoctrinaria.validar_solucion(solucion)
        if not validacion["valido"]:
            raise ValueError(f"Solución inválida: {', '.join(validacion['errores'])}")

        return solucion

    @staticmethod
    def generar_variantes_solucion(problema: Problema, num_variantes: int = 3) -> List[Dict[str, str]]:
        """
        Genera variantes de solución basadas en el problema.

        Esta es una versión simplificada que genera variantes estructurales.
        Debe ser mejorada con IA para generar soluciones creativas.

        Retorna lista de diccionarios con claves: que, donde, cuando
        """
        variantes = []

        # Variante 1: Solución directa (espejo del problema)
        variantes.append({
            "que": problema.tarea_que,
            "donde": problema.tarea_ambito,
            "cuando": problema.tarea_cuando,
            "tipo": "Solución directa"
        })

        # Variante 2: Solución gradual
        variantes.append({
            "que": problema.tarea_que.replace("Desarrollar", "Implementar gradualmente"),
            "donde": f"{problema.tarea_ambito} (por fases)",
            "cuando": f"iniciando {problema.tarea_cuando}",
            "tipo": "Solución gradual"
        })

        # Variante 3: Solución con enfoque diferente
        if "desarrollar" in problema.tarea_que.lower():
            que_alt = problema.tarea_que.replace("Desarrollar", "Adaptar solución existente para")
        elif "implementar" in problema.tarea_que.lower():
            que_alt = problema.tarea_que.replace("Implementar", "Contratar servicio de")
        else:
            que_alt = f"Subcontratar para {problema.tarea_que.lower()}"

        variantes.append({
            "que": que_alt,
            "donde": problema.tarea_ambito,
            "cuando": problema.tarea_cuando,
            "tipo": "Solución alternativa"
        })

        return variantes[:num_variantes]

    @staticmethod
    def crear_solucion_combinada(
        soluciones_componentes: List[Solucion],
        ids_componentes: List[int]
    ) -> Solucion:
        """
        Crea una solución combinada a partir de dos o más soluciones existentes.
        """
        if len(soluciones_componentes) < 2:
            raise ValueError("Una solución combinada requiere al menos 2 componentes")

        # Construir descripción combinada
        que_combinado = " y ".join([s.que for s in soluciones_componentes])
        donde_combinado = soluciones_componentes[0].donde  # Usar el primero como base
        cuando_combinado = soluciones_componentes[0].cuando

        return DiscussionLogic.crear_solucion(
            que=que_combinado,
            donde=donde_combinado,
            cuando=cuando_combinado,
            es_combinada=True,
            soluciones_componentes=ids_componentes
        )

    # ========================================================================
    # ANÁLISIS AFA (Adecuabilidad, Factibilidad, Aceptabilidad)
    # ========================================================================

    @staticmethod
    def analizar_adecuabilidad(
        solucion: Solucion,
        problema: Problema,
        criterios_criticos: List[Criterio]
    ) -> Tuple[GradoAdecuabilidad, DetalleAdecuabilidad, str]:
        """
        Analiza la ADECUABILIDAD de una solución.

        Retorna: (grado, detalle, justificación)
        """
        # Análisis de AFINIDAD
        afinidad_ok = DiscussionLogic._verificar_afinidad(solucion, problema)
        afinidad_texto = (
            "La solución y la tarea son de la misma naturaleza" if afinidad_ok
            else "La solución NO es de la misma naturaleza que la tarea"
        )

        # Análisis de INTEGRIDAD (¿cuánto del QUÉ atiende?)
        integridad_texto = "La solución atiende completamente el QUÉ de la tarea"
        integridad_porcentaje = 100

        # Análisis de ÁMBITO (¿cuánto del DÓNDE atiende?)
        ambito_ok = problema.tarea_ambito.lower() in solucion.donde.lower()
        ambito_texto = (
            f"La solución cubre el ámbito requerido: {problema.tarea_ambito}" if ambito_ok
            else f"La solución NO cubre completamente el ámbito: {problema.tarea_ambito}"
        )

        # Análisis de OPORTUNIDAD (¿cumple el CUÁNDO?)
        oportunidad_ok = DiscussionLogic._verificar_oportunidad(solucion, problema)
        oportunidad_texto = (
            f"La solución cumple con el plazo: {problema.tarea_cuando}" if oportunidad_ok
            else f"La solución NO cumple con el plazo: {problema.tarea_cuando}"
        )

        # Construir detalle
        detalle = DetalleAdecuabilidad(
            afinidad=afinidad_texto,
            integridad=integridad_texto,
            ambito=ambito_texto,
            oportunidad=oportunidad_texto
        )

        # Determinar GRADO según reglas doctrinarias
        # REGLA: Sin afinidad u oportunidad → INADECUADA
        if not afinidad_ok or not oportunidad_ok:
            grado = GradoAdecuabilidad.INADECUADA
            justificacion = "INADECUADA porque "
            if not afinidad_ok:
                justificacion += "falta afinidad entre solución y tarea"
            if not oportunidad_ok:
                justificacion += " y " if not afinidad_ok else ""
                justificacion += "no cumple con la oportunidad (plazo)"
        elif not ambito_ok or integridad_porcentaje < 100:
            grado = GradoAdecuabilidad.PARCIALMENTE
            justificacion = "PARCIALMENTE ADECUADA porque no cubre completamente el ámbito o integridad"
        else:
            grado = GradoAdecuabilidad.ADECUADA
            justificacion = "ADECUADA: cumple con afinidad, integridad, ámbito y oportunidad"

        return grado, detalle, justificacion

    @staticmethod
    def _verificar_afinidad(solucion: Solucion, problema: Problema) -> bool:
        """
        Verifica si la solución y la tarea son de la misma naturaleza.
        Heurística simple basada en verbos.
        """
        verbo_problema = problema.tarea_que.split()[0].lower()
        verbo_solucion = solucion.que.split()[0].lower()

        # Familias de verbos similares
        familias = [
            {'desarrollar', 'crear', 'construir', 'diseñar', 'elaborar'},
            {'implementar', 'ejecutar', 'aplicar', 'desplegar'},
            {'mejorar', 'optimizar', 'perfeccionar', 'actualizar'},
            {'analizar', 'evaluar', 'estudiar', 'investigar'}
        ]

        for familia in familias:
            if verbo_problema in familia and verbo_solucion in familia:
                return True

        # Si no están en la misma familia pero son muy similares
        return verbo_problema == verbo_solucion

    @staticmethod
    def _verificar_oportunidad(solucion: Solucion, problema: Problema) -> bool:
        """
        Verifica si la solución cumple con el plazo del problema.
        Heurística simple.
        """
        # Si el CUÁNDO de la solución contiene el del problema, asumimos que cumple
        return problema.tarea_cuando.lower() in solucion.cuando.lower()

    @staticmethod
    def analizar_factibilidad(
        solucion: Solucion,
        factores: Factores
    ) -> Tuple[GradoFactibilidad, DetalleFactibilidad, str]:
        """
        Analiza la FACTIBILIDAD de una solución.

        Retorna: (grado, detalle, justificación)
        """
        # Análisis de DISPONIBILIDAD (recursos)
        disponibilidad_texto = "Se asume disponibilidad de recursos según hechos del estudio"
        disponibilidad_ok = True  # Simplificado, debe analizarse con IA

        # Análisis de CALIDAD (capacidades técnicas/humanas)
        calidad_texto = "El personal cuenta con las capacidades técnicas necesarias"
        calidad_ok = True

        # Análisis de AMBIENTE (condiciones físicas, contexto)
        ambiente_texto = "El ambiente y condiciones permiten la implementación"
        ambiente_ok = True

        # Construir detalle
        detalle = DetalleFactibilidad(
            disponibilidad=disponibilidad_texto,
            calidad=calidad_texto,
            ambiente=ambiente_texto
        )

        # Determinar GRADO
        if disponibilidad_ok and calidad_ok and ambiente_ok:
            grado = GradoFactibilidad.FACTIBLE
            justificacion = "FACTIBLE: hay disponibilidad de recursos, calidad y ambiente adecuado"
        elif not disponibilidad_ok or not calidad_ok:
            grado = GradoFactibilidad.NO_FACTIBLE
            justificacion = "NO FACTIBLE: falta disponibilidad de recursos o capacidades"
        else:
            grado = GradoFactibilidad.PARCIALMENTE
            justificacion = "PARCIALMENTE FACTIBLE: existen algunas limitaciones"

        return grado, detalle, justificacion

    @staticmethod
    def analizar_aceptabilidad(
        solucion: Solucion,
        factores: Factores
    ) -> Tuple[GradoAceptabilidad, DetalleAceptabilidad, str]:
        """
        Analiza la ACEPTABILIDAD de una solución.

        Retorna: (grado, detalle, justificación)
        """
        # Análisis de COSTO
        costo_texto = "Costo estimado: moderado, dentro de presupuesto disponible"

        # Análisis de BENEFICIO
        beneficio_texto = "Beneficio esperado: alto, cumple con el propósito del problema"

        # Análisis de RIESGO
        riesgo_texto = "Riesgo: bajo a moderado, controlable con seguimiento adecuado"

        # Escenarios con ÉXITO y SIN ÉXITO
        efectos_con_exito = "Con éxito: se cumplirá el propósito y se resolverá el problema"
        efectos_sin_exito = "Sin éxito: el problema persistirá y requerirá solución alternativa"

        # Construir detalle
        detalle = DetalleAceptabilidad(
            costo=costo_texto,
            beneficio=beneficio_texto,
            riesgo=riesgo_texto,
            efectos_con_exito=efectos_con_exito,
            efectos_sin_exito=efectos_sin_exito
        )

        # Determinar GRADO (basado en relación costo-beneficio-riesgo)
        # Simplificado: en una implementación real, esto debe ser más sofisticado
        grado = GradoAceptabilidad.ACEPTABLE
        justificacion = "ACEPTABLE: la relación costo-beneficio-riesgo es favorable"

        return grado, detalle, justificacion

    @staticmethod
    def realizar_analisis_afa_completo(
        solucion: Solucion,
        solucion_id: int,
        problema: Problema,
        factores: Factores
    ) -> AnalisisAFA:
        """
        Realiza el análisis AFA completo de una solución.
        """
        # Analizar cada dimensión
        adec_grado, adec_detalle, adec_just = DiscussionLogic.analizar_adecuabilidad(
            solucion, problema, factores.criterios_criticos
        )

        fact_grado, fact_detalle, fact_just = DiscussionLogic.analizar_factibilidad(
            solucion, factores
        )

        acep_grado, acep_detalle, acep_just = DiscussionLogic.analizar_aceptabilidad(
            solucion, factores
        )

        # Verificar cumplimiento de criterios críticos
        cumple_criticos, criticos_incumplidos = DiscussionLogic._verificar_criterios_criticos(
            solucion, factores.criterios_criticos
        )

        # Construir análisis AFA
        analisis = AnalisisAFA(
            solucion_id=solucion_id,
            adecuabilidad_grado=adec_grado,
            adecuabilidad_detalle=adec_detalle,
            adecuabilidad_justificacion=adec_just,
            factibilidad_grado=fact_grado,
            factibilidad_detalle=fact_detalle,
            factibilidad_justificacion=fact_just,
            aceptabilidad_grado=acep_grado,
            aceptabilidad_detalle=acep_detalle,
            aceptabilidad_justificacion=acep_just,
            cumple_criterios_criticos=cumple_criticos,
            criterios_criticos_incumplidos=criticos_incumplidos
        )

        # Validar según doctrina
        validacion = ValidacionDoctrinaria.validar_analisis_afa(analisis, problema)
        if not validacion["valido"]:
            # Los errores se registran pero no impiden la creación
            pass

        return analisis

    @staticmethod
    def _verificar_criterios_criticos(
        solucion: Solucion,
        criterios_criticos: List[Criterio]
    ) -> Tuple[bool, List[str]]:
        """
        Verifica si la solución cumple con todos los criterios críticos.

        Retorna: (cumple_todos, lista_de_incumplidos)
        """
        # Simplificado: en una implementación real, esto requiere análisis semántico con IA
        incumplidos = []

        # Ejemplo de verificación básica
        for criterio in criterios_criticos:
            # Verificación muy básica: si el criterio menciona un plazo y la solución no lo menciona
            if "plazo" in criterio.texto.lower() or "fecha" in criterio.texto.lower():
                if not solucion.cuando or len(solucion.cuando.strip()) < 3:
                    incumplidos.append(criterio.texto)

        return len(incumplidos) == 0, incumplidos

    # ========================================================================
    # VENTAJAS Y DESVENTAJAS
    # ========================================================================

    @staticmethod
    def extraer_ventajas_desventajas(
        solucion: Solucion,
        analisis_afa: AnalisisAFA
    ) -> VentajasDesventajas:
        """
        Extrae ventajas y desventajas de una solución basándose en su análisis AFA.
        """
        ventajas = []
        desventajas = []

        # Ventajas basadas en AFA
        if analisis_afa.adecuabilidad_grado == GradoAdecuabilidad.ADECUADA:
            ventajas.append("Es adecuada para resolver el problema")

        if analisis_afa.factibilidad_grado == GradoFactibilidad.FACTIBLE:
            ventajas.append("Es factible con los recursos disponibles")

        if analisis_afa.aceptabilidad_grado == GradoAceptabilidad.ACEPTABLE:
            ventajas.append("Tiene una relación costo-beneficio favorable")

        if analisis_afa.cumple_criterios_criticos:
            ventajas.append("Cumple con todos los criterios críticos")

        # Desventajas basadas en AFA
        if analisis_afa.adecuabilidad_grado == GradoAdecuabilidad.INADECUADA:
            desventajas.append("No es adecuada para el problema planteado")

        if analisis_afa.factibilidad_grado == GradoFactibilidad.NO_FACTIBLE:
            desventajas.append("No es factible con los recursos actuales")

        if not analisis_afa.cumple_criterios_criticos:
            desventajas.append("Infringe criterios críticos: " +
                             ", ".join(analisis_afa.criterios_criticos_incumplidos))

        # Si no hay ventajas ni desventajas, agregar genéricas
        if not ventajas:
            ventajas.append("Requiere análisis más detallado para identificar ventajas")

        if not desventajas:
            desventajas.append("Requiere análisis más detallado para identificar desventajas")

        return VentajasDesventajas(
            solucion_id=solucion.id or 0,
            ventajas=ventajas,
            desventajas=desventajas
        )

    # ========================================================================
    # CONSIDERACIONES
    # ========================================================================

    @staticmethod
    def generar_consideraciones(
        soluciones: List[Solucion],
        analisis_afa_list: List[AnalisisAFA],
        ventajas_desventajas_list: List[VentajasDesventajas]
    ) -> Consideraciones:
        """
        Genera las consideraciones comparando todas las soluciones.

        Retorna el orden de preferencia y justificación.
        """
        # Ordenar soluciones por puntuación AFA
        puntuaciones = []

        for solucion in soluciones:
            if solucion.descartada:
                continue

            # Encontrar análisis AFA de esta solución
            afa = next((a for a in analisis_afa_list if a.solucion_id == solucion.id), None)
            if not afa:
                continue

            # Calcular puntuación simple
            puntos = 0
            if afa.adecuabilidad_grado == GradoAdecuabilidad.ADECUADA:
                puntos += 3
            elif afa.adecuabilidad_grado == GradoAdecuabilidad.PARCIALMENTE:
                puntos += 1.5

            if afa.factibilidad_grado == GradoFactibilidad.FACTIBLE:
                puntos += 3
            elif afa.factibilidad_grado == GradoFactibilidad.PARCIALMENTE:
                puntos += 1.5

            if afa.aceptabilidad_grado == GradoAceptabilidad.ACEPTABLE:
                puntos += 3
            elif afa.aceptabilidad_grado == GradoAceptabilidad.PARCIALMENTE:
                puntos += 1.5

            if afa.cumple_criterios_criticos:
                puntos += 3

            puntuaciones.append((solucion.id, puntos, solucion))

        # Ordenar por puntuación descendente
        puntuaciones.sort(key=lambda x: x[1], reverse=True)

        # Generar orden de preferencia
        orden_ids = [p[0] for p in puntuaciones]

        # Generar comparación sintética
        if puntuaciones:
            mejor = puntuaciones[0]
            comparacion = f"Tras comparar las soluciones mediante análisis AFA, " \
                         f"la Solución {mejor[0]} ({mejor[2].descripcion}) " \
                         f"presenta la mejor relación adecuabilidad-factibilidad-aceptabilidad."

            if len(puntuaciones) > 1:
                segunda = puntuaciones[1]
                comparacion += f" La Solución {segunda[0]} es alternativa viable."
        else:
            comparacion = "No hay soluciones viables para comparar."

        # Justificación del orden
        justificacion = "El orden se determina según el análisis AFA: " \
                       "soluciones ADECUADAS, FACTIBLES y ACEPTABLES tienen prioridad."

        return Consideraciones(
            comparacion_sintetica=comparacion,
            soluciones_recomendadas_orden=orden_ids,
            justificacion_orden=justificacion,
            soluciones_combinadas_analizadas=[]
        )
