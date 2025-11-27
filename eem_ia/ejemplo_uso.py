#!/usr/bin/env python3
"""
Script de ejemplo: Crear un Estudio de Estado Mayor completo usando EEM-IA.

Este script demuestra cómo usar la API para crear un E.E.M. de principio a fin.
"""
import requests
import json
from datetime import datetime


class EEMClient:
    """Cliente para interactuar con la API EEM-IA"""

    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.eem_url = f"{base_url}/eem"

    def crear_estudio(self, **kwargs):
        """Crea un nuevo estudio EEM"""
        response = requests.post(f"{self.eem_url}/estudios", json=kwargs)
        response.raise_for_status()
        return response.json()

    def definir_problema(self, estudio_id, **kwargs):
        """Define el problema del estudio"""
        response = requests.post(
            f"{self.eem_url}/estudios/{estudio_id}/problema",
            json=kwargs
        )
        response.raise_for_status()
        return response.json()

    def agregar_factores(self, estudio_id, **kwargs):
        """Agrega factores al estudio"""
        response = requests.post(
            f"{self.eem_url}/estudios/{estudio_id}/factores",
            json=kwargs
        )
        response.raise_for_status()
        return response.json()

    def generar_soluciones(self, estudio_id, num_soluciones=3):
        """Genera soluciones usando IA"""
        response = requests.post(
            f"{self.eem_url}/estudios/{estudio_id}/soluciones/generar",
            json={"num_soluciones": num_soluciones, "usar_asistente_ia": True}
        )
        response.raise_for_status()
        return response.json()

    def analizar_afa(self, estudio_id):
        """Realiza análisis AFA de todas las soluciones"""
        response = requests.post(
            f"{self.eem_url}/estudios/{estudio_id}/analisis/afa",
            json={"usar_asistente_ia": True}
        )
        response.raise_for_status()
        return response.json()

    def obtener_estudio(self, estudio_id):
        """Obtiene el estudio completo"""
        response = requests.get(f"{self.eem_url}/estudios/{estudio_id}")
        response.raise_for_status()
        return response.json()


def ejemplo_completo():
    """
    Ejemplo completo: Crear un E.E.M. para modernización de sistemas de comunicación.
    """
    print("=" * 80)
    print("  EEM-IA - Ejemplo de Uso Completo")
    print("=" * 80)
    print()

    client = EEMClient()

    # 1. CREAR ESTUDIO
    print("1. Creando estudio...")
    estudio = client.crear_estudio(
        organizacion="COMANDO DE COMUNICACIONES Y CIBERDEFENSA",
        lugar="Buenos Aires",
        numero_estudio=f"001/{datetime.now().year}",
        calificacion="RESERVADO",
        directriz_comandante=(
            "Modernizar los sistemas de comunicación táctica para mejorar "
            "la interoperabilidad y seguridad en operaciones conjuntas"
        ),
        situacion_inicial=(
            "Los sistemas de comunicación actuales presentan deficiencias en "
            "interoperabilidad, seguridad cibernética y alcance. Esto genera "
            "vulnerabilidades operacionales y dificulta la coordinación en "
            "operaciones conjuntas."
        ),
        autor="Estado Mayor del Comando de Comunicaciones"
    )

    estudio_id = estudio["id"]
    print(f"   ✓ Estudio creado: ID {estudio_id}")
    print(f"   ✓ Número: {estudio['numero_estudio']}")
    print()

    # 2. DEFINIR PROBLEMA (con asistente IA)
    print("2. Definiendo PROBLEMA (con asistente IA)...")
    problema = client.definir_problema(
        estudio_id=estudio_id,
        efectos_adversos=(
            "Los sistemas de comunicación presentan deficiencias en "
            "interoperabilidad, seguridad y alcance"
        ),
        causas=(
            "Equipamiento obsoleto, falta de estandarización de protocolos "
            "y carencia de capacitación especializada en ciberseguridad"
        ),
        tarea_que="Modernizar",
        tarea_ambito="los sistemas de comunicación táctica del Comando",
        tarea_cuando="antes del 31 de diciembre de 2026",
        proposito=(
            "mejorar la interoperabilidad, seguridad y alcance de las "
            "comunicaciones en operaciones conjuntas"
        ),
        usar_asistente_ia=True
    )

    print(f"   ✓ PROBLEMA definido:")
    print(f"   {problema['enunciado_problema']}")
    print()

    # 3. AGREGAR FACTORES
    print("3. Agregando FACTORES (Criterios, Hechos, Hipótesis)...")
    factores = client.agregar_factores(
        estudio_id=estudio_id,
        criterios_criticos=[
            {
                "texto": "La solución debe estar completamente implementada antes del 31/12/2026",
                "es_critico": True,
                "justificacion": "Plazo establecido en directriz del Comandante"
            },
            {
                "texto": "La solución debe cumplir con normativas de ciberseguridad vigentes",
                "es_critico": True,
                "justificacion": "Requisito de seguridad nacional"
            },
            {
                "texto": "La solución debe ser interoperable con sistemas OTAN",
                "es_critico": True,
                "justificacion": "Requerimiento para operaciones conjuntas"
            }
        ],
        criterios_deseables=[
            {
                "texto": "Sería deseable que la solución minimice costos de mantenimiento",
                "es_critico": False
            },
            {
                "texto": "Se prefiere una solución con componentes de fabricación nacional",
                "es_critico": False
            }
        ],
        hechos=[
            {
                "texto": "El presupuesto asignado para el proyecto es de USD 5 millones",
                "fuente": "Directiva Presupuestaria 2025-2026",
                "verificado": True
            },
            {
                "texto": "Se cuenta con 120 técnicos especializados en comunicaciones",
                "fuente": "Informe de Personal - Comando de Comunicaciones",
                "verificado": True
            },
            {
                "texto": "Existen proveedores nacionales con capacidad de provisión parcial",
                "fuente": "Estudio de Mercado - Jefatura de Logística",
                "verificado": True
            }
        ],
        hipotesis=[
            {
                "texto": "Los proveedores seleccionados estarán disponibles durante todo el proyecto",
                "impacto_si_falla": "Retrasos en la implementación y posibles sobrecostos"
            },
            {
                "texto": "El personal podrá ser capacitado en nuevas tecnologías en 6 meses",
                "impacto_si_falla": "Demoras en puesta operativa del sistema"
            }
        ],
        usar_asistente_ia=True
    )

    print(f"   ✓ Factores agregados:")
    print(f"     - {len(factores['criterios_criticos'])} criterios críticos")
    print(f"     - {len(factores['criterios_deseables'])} criterios deseables")
    print(f"     - {len(factores['hechos'])} hechos")
    print(f"     - {len(factores['hipotesis'])} hipótesis")
    print()

    # 4. GENERAR SOLUCIONES (con IA)
    print("4. Generando POSIBLES SOLUCIONES (con IA)...")
    soluciones = client.generar_soluciones(estudio_id=estudio_id, num_soluciones=4)

    print(f"   ✓ {len(soluciones)} soluciones generadas:")
    for i, sol in enumerate(soluciones, 1):
        print(f"     {i}. {sol['descripcion']}")
    print()

    # 5. ANÁLISIS AFA
    print("5. Realizando ANÁLISIS AFA de todas las soluciones...")
    analisis = client.analizar_afa(estudio_id=estudio_id)

    print(f"   ✓ Análisis AFA completado para {len(analisis)} soluciones")
    for afa in analisis:
        print(f"     Solución {afa['solucion_id']}:")
        print(f"       - Adecuabilidad: {afa['adecuabilidad']['grado']}")
        print(f"       - Factibilidad: {afa['factibilidad']['grado']}")
        print(f"       - Aceptabilidad: {afa['aceptabilidad']['grado']}")
    print()

    # 6. OBTENER ESTUDIO COMPLETO
    print("6. Obteniendo ESTUDIO COMPLETO...")
    estudio_completo = client.obtener_estudio(estudio_id=estudio_id)

    print(f"   ✓ Estudio completo:")
    print(f"     - Estado: {estudio_completo['estado']}")
    print(f"     - Progreso: {estudio_completo['progreso']['porcentaje_completado']}%")
    print(f"     - Fase actual: {estudio_completo['progreso']['fase_actual']}")
    print()

    print("=" * 80)
    print("  ✓ Ejemplo completado exitosamente")
    print("=" * 80)
    print()
    print(f"Para ver el estudio completo, visita:")
    print(f"http://localhost:8000/eem/estudios/{estudio_id}")
    print()

    return estudio_id


if __name__ == "__main__":
    try:
        ejemplo_completo()
    except requests.exceptions.ConnectionError:
        print("ERROR: No se pudo conectar con la API.")
        print("Asegúrate de que el servidor esté ejecutándose:")
        print("  python -m uvicorn api.main:app --reload")
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
