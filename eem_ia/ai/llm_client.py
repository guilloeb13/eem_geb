"""
Cliente para integración con IA (Ollama u otro LLM local).
Proporciona funciones de alto nivel para asistir en cada fase del E.E.M.
"""
import json
import os
from typing import Dict, Any, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ai.prompts import (
    formatear_prompt,
    PROMPT_ANALIZAR_SITUACION,
    PROMPT_REFINAR_PROBLEMA,
    PROMPT_SUGERIR_CRITERIOS,
    PROMPT_SUGERIR_HECHOS,
    PROMPT_IDENTIFICAR_HIPOTESIS,
    PROMPT_GENERAR_SOLUCIONES,
    PROMPT_ANALIZAR_AFA_SOLUCION,
    PROMPT_COMPARAR_SOLUCIONES,
    PROMPT_REDACTAR_CONCLUSION,
    PROMPT_GENERAR_ACCIONES
)


class LLMClient:
    """
    Cliente para interactuar con un modelo de lenguaje local (Ollama).
    """

    def __init__(
        self,
        base_url: str = None,
        model: str = None,
        timeout: int = 120
    ):
        """
        Inicializa el cliente LLM.

        Args:
            base_url: URL base del servidor Ollama (default: http://localhost:11434)
            model: Nombre del modelo a usar (default: llama2 o desde env)
            timeout: Timeout en segundos para las requests
        """
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = model or os.getenv("OLLAMA_MODEL", "llama2")
        self.timeout = timeout

        # Configurar sesión con reintentos
        self.session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def _call_llm(self, prompt: str, format_json: bool = False) -> str:
        """
        Llama al modelo de lenguaje con un prompt.

        Args:
            prompt: El prompt a enviar
            format_json: Si True, solicita respuesta en formato JSON

        Returns:
            La respuesta del modelo como string

        Raises:
            ConnectionError: Si no se puede conectar con Ollama
            ValueError: Si la respuesta no es válida
        """
        try:
            url = f"{self.base_url}/api/generate"

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }

            if format_json:
                payload["format"] = "json"

            response = self.session.post(
                url,
                json=payload,
                timeout=self.timeout
            )

            response.raise_for_status()

            result = response.json()
            return result.get("response", "")

        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"No se pudo conectar con Ollama en {self.base_url}. "
                "Asegúrate de que Ollama esté ejecutándose."
            )
        except requests.exceptions.Timeout:
            raise TimeoutError(
                f"La solicitud a Ollama excedió el timeout de {self.timeout} segundos"
            )
        except Exception as e:
            raise ValueError(f"Error al llamar a Ollama: {str(e)}")

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Parsea una respuesta JSON del LLM, con manejo de errores.
        """
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Intentar extraer JSON si está embebido en texto
            try:
                start = response.find('{')
                end = response.rfind('}') + 1
                if start >= 0 and end > start:
                    return json.loads(response[start:end])
            except:
                pass

            # Si falla, retornar error
            return {
                "error": "No se pudo parsear la respuesta JSON",
                "raw_response": response
            }

    # ========================================================================
    # FUNCIONES PARA PROBLEMA (Párrafo A)
    # ========================================================================

    def analyze_problem_context(
        self,
        situacion: str,
        directriz: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analiza una situación incómoda y ayuda a identificar el problema.

        Returns:
            Dict con: efectos_adversos, causas, tarea_que, tarea_ambito, tarea_cuando, proposito
        """
        prompt = formatear_prompt(
            PROMPT_ANALIZAR_SITUACION,
            situacion=situacion,
            directriz=directriz or "No especificada"
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    def refine_problem(
        self,
        efectos_adversos: str,
        causas: str,
        tarea: str,
        proposito: str
    ) -> Dict[str, Any]:
        """
        Refina el enunciado del problema para cumplir con la doctrina.

        Returns:
            Dict con: tarea_que_mejorado, tarea_ambito_mejorado, tarea_cuando_mejorado,
                     proposito_mejorado, sugerencias
        """
        prompt = formatear_prompt(
            PROMPT_REFINAR_PROBLEMA,
            efectos_adversos=efectos_adversos,
            causas=causas,
            tarea=tarea,
            proposito=proposito
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    # ========================================================================
    # FUNCIONES PARA FACTORES (Párrafo B)
    # ========================================================================

    def suggest_criteria(
        self,
        enunciado_problema: str,
        directriz: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Sugiere criterios críticos y deseables basados en el problema.

        Returns:
            Dict con: criterios_criticos, criterios_deseables
        """
        prompt = formatear_prompt(
            PROMPT_SUGERIR_CRITERIOS,
            enunciado_problema=enunciado_problema,
            directriz=directriz or "No especificada"
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    def suggest_facts(
        self,
        enunciado_problema: str,
        contexto: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Sugiere hechos relevantes relacionados con el problema.

        Returns:
            Dict con: hechos
        """
        prompt = formatear_prompt(
            PROMPT_SUGERIR_HECHOS,
            enunciado_problema=enunciado_problema,
            contexto=contexto or ""
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    def identify_hypotheses(
        self,
        enunciado_problema: str,
        soluciones: str
    ) -> Dict[str, Any]:
        """
        Identifica hipótesis necesarias en futuro del indicativo.

        Returns:
            Dict con: hipotesis
        """
        prompt = formatear_prompt(
            PROMPT_IDENTIFICAR_HIPOTESIS,
            enunciado_problema=enunciado_problema,
            soluciones=soluciones
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    # ========================================================================
    # FUNCIONES PARA SOLUCIONES (Párrafo C)
    # ========================================================================

    def generate_solutions(
        self,
        enunciado_problema: str,
        criterios_criticos: str,
        hechos: str
    ) -> Dict[str, Any]:
        """
        Genera posibles soluciones al problema.

        Returns:
            Dict con: soluciones
        """
        prompt = formatear_prompt(
            PROMPT_GENERAR_SOLUCIONES,
            enunciado_problema=enunciado_problema,
            criterios_criticos=criterios_criticos,
            hechos=hechos
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    def analyze_afa(
        self,
        enunciado_problema: str,
        solucion: str,
        criterios_criticos: str,
        hechos: str,
        hipotesis: str
    ) -> Dict[str, Any]:
        """
        Realiza el análisis AFA de una solución.

        Returns:
            Dict con: adecuabilidad, factibilidad, aceptabilidad, cumple_criterios_criticos
        """
        prompt = formatear_prompt(
            PROMPT_ANALIZAR_AFA_SOLUCION,
            enunciado_problema=enunciado_problema,
            solucion=solucion,
            criterios_criticos=criterios_criticos,
            hechos=hechos,
            hipotesis=hipotesis
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    def compare_solutions(
        self,
        soluciones_afa: str
    ) -> Dict[str, Any]:
        """
        Compara soluciones y genera consideraciones.

        Returns:
            Dict con: comparacion_sintetica, orden_preferencia, justificacion_orden
        """
        prompt = formatear_prompt(
            PROMPT_COMPARAR_SOLUCIONES,
            soluciones_afa=soluciones_afa
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    # ========================================================================
    # FUNCIONES PARA CONCLUSIÓN Y ACCIONES
    # ========================================================================

    def draft_conclusion(
        self,
        solucion_recomendada: str,
        justificacion: str,
        hipotesis_criticas: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Redacta la conclusión del estudio.

        Returns:
            Dict con: texto_conclusion, requiere_soluciones_alternas, condiciones_alternas
        """
        prompt = formatear_prompt(
            PROMPT_REDACTAR_CONCLUSION,
            solucion_recomendada=solucion_recomendada,
            justificacion=justificacion,
            hipotesis_criticas=hipotesis_criticas or "Ninguna"
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    def draft_actions(
        self,
        solucion_recomendada: str
    ) -> Dict[str, Any]:
        """
        Genera acciones recomendadas.

        Returns:
            Dict con: acciones
        """
        prompt = formatear_prompt(
            PROMPT_GENERAR_ACCIONES,
            solucion_recomendada=solucion_recomendada
        )

        response = self._call_llm(prompt, format_json=True)
        return self._parse_json_response(response)

    # ========================================================================
    # UTILIDADES
    # ========================================================================

    def check_connection(self) -> bool:
        """
        Verifica si el servidor Ollama está disponible.

        Returns:
            True si está disponible, False si no
        """
        try:
            url = f"{self.base_url}/api/tags"
            response = self.session.get(url, timeout=5)
            return response.status_code == 200
        except:
            return False

    def list_models(self) -> list:
        """
        Lista los modelos disponibles en Ollama.

        Returns:
            Lista de nombres de modelos
        """
        try:
            url = f"{self.base_url}/api/tags"
            response = self.session.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except:
            return []
