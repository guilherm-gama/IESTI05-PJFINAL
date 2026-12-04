"""Interface de hardware com o STM32 via Bridge RPC."""

from typing import Dict, Any


class HardwareInterface:
    """Abstrai leitura de sensores e acionamento de atuadores no MCU."""

    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config

    def read_sensors(self) -> Dict[str, Any]:
        """Retorna telemetria atual dos sensores (gas e proximidade)."""
        raise NotImplementedError("Implementar chamada Bridge RPC para leitura dos sensores.")

    def set_led_state(self, state: str) -> bool:
        """Define o estado visual dos LEDs (normal, warning, critical)."""
        raise NotImplementedError("Implementar chamada Bridge RPC para controle de LED.")

    def set_buzzer(self, active: bool) -> bool:
        """Liga ou desliga o buzzer de alerta."""
        raise NotImplementedError("Implementar chamada Bridge RPC para controle do buzzer.")
