"""
Tests unitarios para la lógica de DISCUSIÓN (Párrafo C).
Incluye: Soluciones, Análisis AFA, Ventajas/Desventajas, Consideraciones
"""
import pytest
from core.models import Problema, Solucion, Factores, Criterio, Hecho, Hipotesis
from doctrinal.discussion_logic import DiscussionLogic


@pytest.fixture
def problema_ejemplo():
    """Fixture: Problema de ejemplo para los tests"""
    return Problema(
        efectos_adversos="La gestión de inventario es ineficiente",
        causas="Falta de sistema automatizado",
        tarea_que="Desarrollar",
        tarea_ambito="un sistema de gestión de inventario en el Comando Logístico",
        tarea_cuando="antes del 31 de diciembre de 2025",
        proposito="optimizar el control de recursos materiales",
        enunciado_problema="Desarrollar un sistema de gestión de inventario en el Comando Logístico antes del 31 de diciembre de 2025, a fin de optimizar el control de recursos materiales"
    )


@pytest.fixture
def factores_ejemplo():
    """Fixture: Factores de ejemplo"""
    return Factores(
        criterios_criticos=[
            Criterio(texto="La solución debe estar operativa antes del 31 de diciembre de 2025", es_critico=True),
            Criterio(texto="La solución debe cumplir con normas de seguridad de datos", es_critico=True)
        ],
        hechos=[
            Hecho(texto="Se cuenta con presupuesto asignado para el proyecto"),
            Hecho(texto="El personal del Comando Logístico tiene capacitación básica en informática")
        ],
        hipotesis=[
            Hipotesis(texto="El proveedor de software estará disponible durante todo el proyecto")
        ]
    )


def test_crear_solucion_valida(problema_ejemplo):
    """
    Test: Crear una solución válida.
    """
    solucion = DiscussionLogic.crear_solucion(
        que="Desarrollar",
        donde="en el Comando Logístico",
        cuando="durante el año 2025"
    )

    assert solucion.que == "Desarrollar"
    assert solucion.donde == "en el Comando Logístico"
    assert solucion.cuando == "durante el año 2025"
    assert solucion.es_combinada is False


def test_generar_variantes_solucion(problema_ejemplo):
    """
    Test: Generar variantes de solución a partir de un problema.
    """
    variantes = DiscussionLogic.generar_variantes_solucion(problema_ejemplo, num_variantes=3)

    assert len(variantes) == 3
    assert all("que" in v and "donde" in v and "cuando" in v for v in variantes)

    # Verificar que las variantes sean diferentes
    descripciones = [v["que"] for v in variantes]
    assert len(set(descripciones)) > 1  # Al menos 2 diferentes


def test_analizar_adecuabilidad(problema_ejemplo, factores_ejemplo):
    """
    Test: Analizar adecuabilidad de una solución.
    """
    solucion = Solucion(
        id=1,
        descripcion="Desarrollar sistema en el Comando Logístico durante 2025",
        que="Desarrollar",
        donde="en el Comando Logístico",
        cuando="durante el año 2025"
    )

    grado, detalle, justificacion = DiscussionLogic.analizar_adecuabilidad(
        solucion=solucion,
        problema=problema_ejemplo,
        criterios_criticos=factores_ejemplo.criterios_criticos
    )

    assert grado is not None
    assert detalle is not None
    assert len(justificacion) > 0
    assert hasattr(detalle, "afinidad")
    assert hasattr(detalle, "integridad")
    assert hasattr(detalle, "ambito")
    assert hasattr(detalle, "oportunidad")


def test_analizar_factibilidad(factores_ejemplo):
    """
    Test: Analizar factibilidad de una solución.
    """
    solucion = Solucion(
        id=1,
        descripcion="Desarrollar sistema",
        que="Desarrollar",
        donde="en el Comando Logístico",
        cuando="durante 2025"
    )

    grado, detalle, justificacion = DiscussionLogic.analizar_factibilidad(
        solucion=solucion,
        factores=factores_ejemplo
    )

    assert grado is not None
    assert detalle is not None
    assert len(justificacion) > 0
    assert hasattr(detalle, "disponibilidad")
    assert hasattr(detalle, "calidad")
    assert hasattr(detalle, "ambiente")


def test_realizar_analisis_afa_completo(problema_ejemplo, factores_ejemplo):
    """
    Test: Realizar análisis AFA completo de una solución.
    """
    solucion = Solucion(
        id=1,
        descripcion="Desarrollar sistema en el Comando Logístico durante 2025",
        que="Desarrollar",
        donde="en el Comando Logístico",
        cuando="durante el año 2025"
    )

    analisis = DiscussionLogic.realizar_analisis_afa_completo(
        solucion=solucion,
        solucion_id=1,
        problema=problema_ejemplo,
        factores=factores_ejemplo
    )

    assert analisis.solucion_id == 1
    assert analisis.adecuabilidad_grado is not None
    assert analisis.factibilidad_grado is not None
    assert analisis.aceptabilidad_grado is not None
    assert isinstance(analisis.cumple_criterios_criticos, bool)


def test_extraer_ventajas_desventajas(problema_ejemplo, factores_ejemplo):
    """
    Test: Extraer ventajas y desventajas de una solución basándose en AFA.
    """
    solucion = Solucion(
        id=1,
        descripcion="Desarrollar sistema",
        que="Desarrollar",
        donde="en el Comando Logístico",
        cuando="durante 2025"
    )

    analisis = DiscussionLogic.realizar_analisis_afa_completo(
        solucion=solucion,
        solucion_id=1,
        problema=problema_ejemplo,
        factores=factores_ejemplo
    )

    vent_desv = DiscussionLogic.extraer_ventajas_desventajas(solucion, analisis)

    assert vent_desv.solucion_id == 1
    assert isinstance(vent_desv.ventajas, list)
    assert isinstance(vent_desv.desventajas, list)
    assert len(vent_desv.ventajas) > 0 or len(vent_desv.desventajas) > 0


def test_crear_solucion_combinada():
    """
    Test: Crear una solución combinada a partir de dos soluciones.
    """
    sol1 = Solucion(id=1, que="Desarrollar", donde="en Comando A", cuando="en 2025", descripcion="Sol 1")
    sol2 = Solucion(id=2, que="Implementar", donde="en Comando B", cuando="en 2025", descripcion="Sol 2")

    combinada = DiscussionLogic.crear_solucion_combinada(
        soluciones_componentes=[sol1, sol2],
        ids_componentes=[1, 2]
    )

    assert combinada.es_combinada is True
    assert len(combinada.soluciones_componentes) == 2
    assert 1 in combinada.soluciones_componentes
    assert 2 in combinada.soluciones_componentes


def test_generar_consideraciones():
    """
    Test: Generar consideraciones comparando soluciones.
    """
    from core.models import AnalisisAFA, GradoAdecuabilidad, GradoFactibilidad, GradoAceptabilidad
    from core.models import DetalleAdecuabilidad, DetalleFactibilidad, DetalleAceptabilidad

    # Crear soluciones de prueba
    sol1 = Solucion(id=1, que="Desarrollar", donde="X", cuando="Y", descripcion="Sol 1")
    sol2 = Solucion(id=2, que="Implementar", donde="X", cuando="Y", descripcion="Sol 2")

    # Crear análisis AFA de prueba
    afa1 = AnalisisAFA(
        solucion_id=1,
        adecuabilidad_grado=GradoAdecuabilidad.ADECUADA,
        adecuabilidad_detalle=DetalleAdecuabilidad(afinidad="OK", integridad="OK", ambito="OK", oportunidad="OK"),
        adecuabilidad_justificacion="Adecuada",
        factibilidad_grado=GradoFactibilidad.FACTIBLE,
        factibilidad_detalle=DetalleFactibilidad(disponibilidad="OK", calidad="OK", ambiente="OK"),
        factibilidad_justificacion="Factible",
        aceptabilidad_grado=GradoAceptabilidad.ACEPTABLE,
        aceptabilidad_detalle=DetalleAceptabilidad(
            costo="OK", beneficio="OK", riesgo="OK",
            efectos_con_exito="OK", efectos_sin_exito="OK"
        ),
        aceptabilidad_justificacion="Aceptable",
        cumple_criterios_criticos=True
    )

    afa2 = AnalisisAFA(
        solucion_id=2,
        adecuabilidad_grado=GradoAdecuabilidad.PARCIALMENTE,
        adecuabilidad_detalle=DetalleAdecuabilidad(afinidad="OK", integridad="OK", ambito="Parcial", oportunidad="OK"),
        adecuabilidad_justificacion="Parcialmente adecuada",
        factibilidad_grado=GradoFactibilidad.FACTIBLE,
        factibilidad_detalle=DetalleFactibilidad(disponibilidad="OK", calidad="OK", ambiente="OK"),
        factibilidad_justificacion="Factible",
        aceptabilidad_grado=GradoAceptabilidad.ACEPTABLE,
        aceptabilidad_detalle=DetalleAceptabilidad(
            costo="OK", beneficio="OK", riesgo="OK",
            efectos_con_exito="OK", efectos_sin_exito="OK"
        ),
        aceptabilidad_justificacion="Aceptable",
        cumple_criterios_criticos=True
    )

    consideraciones = DiscussionLogic.generar_consideraciones(
        soluciones=[sol1, sol2],
        analisis_afa_list=[afa1, afa2],
        ventajas_desventajas_list=[]
    )

    assert consideraciones is not None
    assert len(consideraciones.soluciones_recomendadas_orden) > 0
    assert consideraciones.soluciones_recomendadas_orden[0] == 1  # Sol1 debería ser la primera (mejor AFA)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
