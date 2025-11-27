"""
Tests unitarios para la lógica del PROBLEMA (Párrafo A).
"""
import pytest
from core.models import Problema
from doctrinal.problem_logic import ProblemLogic


def test_construir_problema_valido():
    """
    Test: Construir un problema con datos válidos.
    """
    problema = ProblemLogic.construir_problema(
        efectos_adversos="La planificación operacional es ineficiente y lenta",
        causas="Falta de herramientas digitales y procesos estandarizados",
        tarea_que="Desarrollar",
        tarea_ambito="un sistema de gestión de planificación en el Comando de Operaciones",
        tarea_cuando="antes del 31 de diciembre de 2025",
        proposito="mejorar la eficiencia y rapidez de la planificación operacional"
    )

    assert problema.enunciado_problema != ""
    assert "Desarrollar" in problema.enunciado_problema
    assert "a fin de" in problema.enunciado_problema
    assert problema.tarea_que == "Desarrollar"
    assert problema.proposito == "mejorar la eficiencia y rapidez de la planificación operacional"


def test_validar_verbo_infinitivo_correcto():
    """
    Test: Validar que verbos en infinitivo sean aceptados.
    """
    from core.validation import ValidacionDoctrinaria

    es_valido, mensaje = ValidacionDoctrinaria.validar_verbo_infinitivo("Desarrollar un sistema")
    assert es_valido is True

    es_valido, mensaje = ValidacionDoctrinaria.validar_verbo_infinitivo("Implementar procesos")
    assert es_valido is True

    es_valido, mensaje = ValidacionDoctrinaria.validar_verbo_infinitivo("Construir infraestructura")
    assert es_valido is True


def test_validar_verbo_infinitivo_incorrecto():
    """
    Test: Validar que verbos NO en infinitivo sean rechazados.
    """
    from core.validation import ValidacionDoctrinaria

    es_valido, mensaje = ValidacionDoctrinaria.validar_verbo_infinitivo("Desarrollo del sistema")
    assert es_valido is False

    es_valido, mensaje = ValidacionDoctrinaria.validar_verbo_infinitivo("Implementación de procesos")
    assert es_valido is False


def test_validar_problema_completo():
    """
    Test: Validar que un problema completo pase todas las validaciones.
    """
    problema = Problema(
        efectos_adversos="Deficiencias en la comunicación táctica",
        causas="Equipos obsoletos y falta de capacitación",
        tarea_que="Modernizar",
        tarea_ambito="los sistemas de comunicación en las unidades de primera línea",
        tarea_cuando="durante el próximo ciclo presupuestario",
        proposito="garantizar comunicaciones efectivas en operaciones",
        enunciado_problema=""
    )

    problema.construir_enunciado()

    validacion = ProblemLogic.validar_problema(problema)

    assert validacion["valido"] is True
    assert len(validacion["errores"]) == 0


def test_extraer_componentes_tarea():
    """
    Test: Extraer componentes QUÉ/DÓNDE/CUÁNDO de una tarea completa.
    """
    tarea_completa = "Implementar un programa de capacitación en el Comando de Instrucción durante el año 2025"

    componentes = ProblemLogic.extraer_componentes_tarea(tarea_completa)

    assert componentes["que"] == "Implementar"
    assert "Comando de Instrucción" in componentes["donde"] or "año 2025" in componentes["cuando"]


def test_reformular_problema():
    """
    Test: Reformular un problema existente con nuevos datos.
    """
    problema_original = ProblemLogic.construir_problema(
        efectos_adversos="Problema original",
        causas="Causas originales",
        tarea_que="Desarrollar",
        tarea_ambito="ámbito original",
        tarea_cuando="plazo original",
        proposito="propósito original"
    )

    problema_reformulado = ProblemLogic.reformular_problema(
        problema_actual=problema_original,
        nuevos_datos={
            "tarea_que": "Implementar",
            "proposito": "nuevo propósito"
        }
    )

    assert problema_reformulado.tarea_que == "Implementar"
    assert problema_reformulado.proposito == "nuevo propósito"
    # Los demás campos deben mantenerse
    assert problema_reformulado.efectos_adversos == "Problema original"


def test_problema_con_verbo_no_infinitivo_falla():
    """
    Test: Un problema con verbo NO en infinitivo debe fallar la validación.
    """
    with pytest.raises(ValueError, match="infinitivo"):
        problema = Problema(
            efectos_adversos="Problema",
            causas="Causas",
            tarea_que="Desarrollo",  # NO es infinitivo
            tarea_ambito="ámbito",
            tarea_cuando="plazo",
            proposito="propósito",
            enunciado_problema=""
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
