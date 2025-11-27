"""
Lógica doctrinaria para ACCIONES RECOMENDADAS (Párrafo E).
Genera acciones en infinitivo con destinatarios específicos.
"""
from typing import List, Dict
from core.models import AccionesRecomendadas, Accion, Solucion, Conclusion


class ActionsLogic:
    """
    Gestiona las acciones recomendadas del E.E.M. según doctrina.
    """

    @staticmethod
    def generar_acciones_desde_solucion(
        solucion_recomendada: Solucion,
        conclusion: Conclusion = None
    ) -> AccionesRecomendadas:
        """
        Genera acciones recomendadas basadas en la solución seleccionada.

        Las acciones deben:
        - Estar en infinitivo
        - Tener destinatario claro
        - Ser claras, precisas y concisas
        - Estar ordenadas lógicamente
        """
        acciones = []

        # Acción 1: Aprobar la solución (al Comandante/Jefe)
        acciones.append(
            ActionsLogic.crear_accion(
                destinatario="Comandante",
                texto=f"Aprobar la solución: {solucion_recomendada.descripcion}",
                orden=1
            )
        )

        # Acción 2: Emitir directiva de implementación
        acciones.append(
            ActionsLogic.crear_accion(
                destinatario="Jefatura de Operaciones",
                texto=f"Emitir directiva de implementación de la solución",
                referencia_anexo="Anexo A - Directiva de Implementación",
                orden=2
            )
        )

        # Acción 3: Asignar recursos
        acciones.append(
            ActionsLogic.crear_accion(
                destinatario="Jefatura de Logística",
                texto="Asignar los recursos necesarios para la implementación",
                orden=3
            )
        )

        # Acción 4: Designar responsables
        acciones.append(
            ActionsLogic.crear_accion(
                destinatario="Jefatura de Personal",
                texto="Designar los oficiales responsables de la ejecución",
                orden=4
            )
        )

        # Acción 5: Establecer seguimiento
        acciones.append(
            ActionsLogic.crear_accion(
                destinatario="Estado Mayor",
                texto="Establecer mecanismos de seguimiento y control de la implementación",
                orden=5
            )
        )

        # Acciones alternas (si hay soluciones alternas en la conclusión)
        acciones_alternas = []
        if conclusion and conclusion.soluciones_alternas_ids:
            acciones_alternas.append(
                ActionsLogic.crear_accion(
                    destinatario="Estado Mayor",
                    texto="Monitorear el cumplimiento de las hipótesis críticas",
                    orden=1
                )
            )
            acciones_alternas.append(
                ActionsLogic.crear_accion(
                    destinatario="Comandante",
                    texto="Activar soluciones alternas en caso de que las hipótesis no se confirmen",
                    orden=2
                )
            )

        return AccionesRecomendadas(
            acciones=acciones,
            acciones_alternas=acciones_alternas
        )

    @staticmethod
    def crear_accion(
        destinatario: str,
        texto: str,
        referencia_anexo: str = None,
        orden: int = 1
    ) -> Accion:
        """
        Crea una acción recomendada validando su formato.
        """
        accion = Accion(
            destinatario=destinatario.strip(),
            texto=texto.strip(),
            referencia_anexo=referencia_anexo,
            orden=orden
        )

        # La validación se hace en el modelo Pydantic (verbo infinitivo)
        return accion

    @staticmethod
    def agregar_accion_personalizada(
        acciones_actuales: AccionesRecomendadas,
        destinatario: str,
        texto: str,
        referencia_anexo: str = None,
        es_alterna: bool = False
    ) -> AccionesRecomendadas:
        """
        Agrega una acción personalizada a las acciones existentes.
        """
        nuevo_orden = len(acciones_actuales.acciones) + 1

        nueva_accion = ActionsLogic.crear_accion(
            destinatario=destinatario,
            texto=texto,
            referencia_anexo=referencia_anexo,
            orden=nuevo_orden
        )

        if es_alterna:
            acciones_actuales.acciones_alternas.append(nueva_accion)
        else:
            acciones_actuales.acciones.append(nueva_accion)

        return acciones_actuales

    @staticmethod
    def generar_acciones_por_tipo_solucion(
        solucion: Solucion
    ) -> List[Dict[str, str]]:
        """
        Genera sugerencias de acciones según el tipo de solución.

        Retorna lista de diccionarios con claves: destinatario, texto, anexo
        """
        acciones_sugeridas = []

        # Analizar el verbo de la solución para sugerir acciones específicas
        verbo_solucion = solucion.que.split()[0].lower()

        if verbo_solucion in ['desarrollar', 'crear', 'diseñar']:
            acciones_sugeridas.extend([
                {
                    "destinatario": "Jefatura de Tecnología",
                    "texto": "Conformar el equipo de desarrollo del proyecto",
                    "anexo": None
                },
                {
                    "destinatario": "Jefatura de Logística",
                    "texto": "Proveer los recursos tecnológicos necesarios",
                    "anexo": None
                }
            ])

        elif verbo_solucion in ['implementar', 'ejecutar', 'desplegar']:
            acciones_sugeridas.extend([
                {
                    "destinatario": "Jefatura de Operaciones",
                    "texto": "Coordinar la implementación según cronograma",
                    "anexo": "Anexo B - Cronograma de Implementación"
                },
                {
                    "destinatario": "Jefatura de Personal",
                    "texto": "Capacitar al personal involucrado en la implementación",
                    "anexo": None
                }
            ])

        elif verbo_solucion in ['mejorar', 'optimizar', 'actualizar']:
            acciones_sugeridas.extend([
                {
                    "destinatario": "Jefatura responsable del área",
                    "texto": "Analizar los procesos actuales y proponer mejoras",
                    "anexo": None
                },
                {
                    "destinatario": "Estado Mayor",
                    "texto": "Evaluar el impacto de las mejoras implementadas",
                    "anexo": None
                }
            ])

        # Acciones comunes a todas las soluciones
        acciones_sugeridas.extend([
            {
                "destinatario": "Comandante",
                "texto": "Aprobar el plan de implementación",
                "anexo": "Anexo A - Plan de Implementación"
            },
            {
                "destinatario": "Estado Mayor",
                "texto": "Informar periódicamente el avance de la implementación",
                "anexo": None
            }
        ])

        return acciones_sugeridas

    @staticmethod
    def validar_acciones(acciones: AccionesRecomendadas) -> dict:
        """
        Valida que las acciones estén correctamente formuladas.
        """
        errores = []
        advertencias = []

        # Debe haber al menos una acción
        if not acciones.acciones or len(acciones.acciones) == 0:
            errores.append("Debe haber al menos una acción recomendada")

        # Validar cada acción
        for i, accion in enumerate(acciones.acciones):
            # Validar que tenga destinatario
            if not accion.destinatario or len(accion.destinatario.strip()) == 0:
                errores.append(f"Acción {i+1}: falta el destinatario")

            # Validar que el texto no sea muy breve
            if len(accion.texto.strip()) < 10:
                advertencias.append(f"Acción {i+1}: el texto es muy breve")

            # Advertir si el orden no es secuencial
            if accion.orden != i + 1:
                advertencias.append(
                    f"Acción {i+1}: el orden ({accion.orden}) no es secuencial"
                )

        # Verificar que no haya acciones duplicadas
        textos = [a.texto.lower() for a in acciones.acciones]
        if len(textos) != len(set(textos)):
            advertencias.append("Hay acciones duplicadas")

        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "advertencias": advertencias
        }

    @staticmethod
    def ordenar_acciones_logicamente(acciones: List[Accion]) -> List[Accion]:
        """
        Ordena las acciones en secuencia lógica:
        1. Aprobación (Comandante)
        2. Directivas/órdenes (Jefaturas)
        3. Asignación de recursos
        4. Ejecución
        5. Seguimiento

        Retorna lista ordenada.
        """
        # Categorías de prioridad
        prioridades = {
            "aprobar": 1,
            "autorizar": 1,
            "emitir": 2,
            "dictar": 2,
            "asignar": 3,
            "proveer": 3,
            "designar": 3,
            "ejecutar": 4,
            "implementar": 4,
            "coordinar": 4,
            "informar": 5,
            "evaluar": 5,
            "monitorear": 5
        }

        # Asignar prioridad a cada acción
        for accion in acciones:
            primera_palabra = accion.texto.split()[0].lower()
            accion.orden = prioridades.get(primera_palabra, 99)

        # Ordenar por prioridad
        acciones_ordenadas = sorted(acciones, key=lambda a: a.orden)

        # Reasignar órdenes secuenciales
        for i, accion in enumerate(acciones_ordenadas):
            accion.orden = i + 1

        return acciones_ordenadas
