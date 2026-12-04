"""Modulo de inferencia local com SLM via llama-server e Function Calling."""

from typing import Dict, Any, Callable
from pydantic import BaseModel, Field


class SafetyAssessment(BaseModel):
    """Estrutura de saida esperada do SLM para avaliacao de risco."""

    severity: str = Field(..., description="low, medium ou high")
    led_state: str = Field(..., description="normal, warning ou critical")
    buzzer_active: bool = Field(..., description="True para acionar alarme sonoro")
    report: str = Field(..., description="Parecer tecnico resumido para o operador")


class SLMInferenceClient:
    """Cliente HTTP para o llama-server local com suporte a ferramentas."""

    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config

    def analyze_telemetry(
        self,
        telemetry: Dict[str, Any],
        tools: Dict[str, Callable[..., Any]],
        operator_query: str = "",
    ) -> SafetyAssessment:
        """Envia telemetria ao SLM, executa tool calls e retorna parecer validado."""
        raise NotImplementedError("Implementar chamada ao llama-server com Function Calling.")
