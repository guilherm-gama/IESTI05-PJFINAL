# Guia do Membro: Jonny — Integracao Python, Logging & Interface

## Escopo
Responsavel pela orquestracao do sistema em Python (`hardware.py`, `main.py`, `utils.py`), persistencia de dados/metricas exigidas pelo edital e interface de operacao (terminal interativo e/ou dashboard Flask).

## O que Reaproveitar de `refs_labs/`
- `refs_labs/lab13_dual_brain/physical-ai-dengue/python/main.py`: exemplo funcional de app Python no Arduino UNO Q usando Bridge RPC + servidor web Flask.
- `refs_labs/lab13_dual_brain/physical-ai-dengue/app.yaml`: manifesto de aplicacao para rodar com `arduino-app-cli`.

## Tarefas
1. **Modulo `hardware.py`:**
   - Encapsular as chamadas Bridge RPC definidas pelo Igor (`read_sensors()`, `set_led()`, `set_buzzer()`).
   - Tratar erros de comunicacao com o STM32 (ex.: timeout ou valores fora de faixa) sem derrubar a aplicacao.
2. **Logging e Metricas (`utils.py` e `data/`):**
   - Salvar continuamente em CSV/JSON: timestamp, leituras dos sensores, decisao do SLM, comandos enviados aos atuadores e latencia de inferencia.
   - Manter historico de comandos e estatisticas basicas (CPU, RAM, tempo medio de resposta).
3. **Orquestracao e Interface (`main.py`):**
   - Integrar `hardware.py` + `inference.py` lendo parametros de `config.yaml`.
   - Disponibilizar interface clara para demonstracao: terminal interativo (permitindo perguntas do operador ao Co-Piloto) e/ou dashboard Flask em tempo real mostrando sensores, status dos atuadores e ultimo parecer do SLM.
4. **Testes (`tests/`):**
   - Criar testes unitarios basicos com `pytest` para validacao de parsing, logging e fallback de erro.

## Entregaveis
1. **Camada de Hardware Python (`hardware.py`):** Metodos `read_sensors()`, `set_led_state()` e `set_buzzer()` integrados ao Bridge RPC com tratamento de excecoes e timeouts.
2. **Aplicacao Principal e Utilitarios (`main.py`, `utils.py`, `config.yaml`):**
   - Fluxo continuo funcional lendo configuracoes de `config.yaml`.
   - Interface de usuario operacional (terminal interativo e/ou painel web Flask) exibindo leituras, status e pareceres em tempo real.
3. **Persistencia e Metricas (`data/`):**
   - Geracao automatica de `data/sensor_log.csv`, `data/command_history.json` e `data/performance_metrics.json`.
4. **Suite de Testes (`tests/`):** Scripts `pytest` cobrindo funcoes criticas (leitura/validacao de dados, logging e tratamento de falhas).
