# Guia do Membro: Guilherme — Motor de IA, Prompts & Function Calling

## Escopo
Responsavel pela camada de inferencia local no Linux do Arduino UNO Q (`inference.py`), garantindo que o SLM avalie o contexto combinado dos sensores, acione os atuadores via *Function Calling* e gere pareceres tecnicos confiaveis em JSON/texto.

## O que Reaproveitar de `refs_labs/`
- `refs_labs/lab13_dual_brain/systemctl_post_reboot.txt`: configuracao de referencia do `llama-server.service` via `systemd` na porta `8080` (sobrevivendo a reboot).
- `refs_labs/lab11_json/qwen_client.py` e `qwen_json_sensor.py`: cliente Python para a API OpenAI-compativel do `llama-server` com forcamento de JSON estrito.
- `refs_labs/lab12_agent/agentic/agent_tools_demo.py` e `refs_labs/lab12_agent/edge-agent/python/main.py`: loop de *Tool/Function Calling* acionando atuadores via Bridge RPC.
- `refs_labs/lab14_rag/`: pipeline pronto com `sqlite-vec` e `bge-small-en-v1.5-q8_0.gguf`, caso a equipe opte por incluir consulta RAG a uma mini-base de normas de seguranca.

## Tarefas
1. **Servico SLM na Placa:** Validar o `llama-server` rodando localmente em 4-bit (`Qwen_Qwen3.5-0.8B-Q4_K_M.gguf` ou `Llama-3.2-1B-Instruct-Q4_K_M.gguf`), respeitando o limite de RAM do UNO Q (~2.1 GB max para modelo + contexto).
2. **Modulo `inference.py`:**
   - Implementar cliente HTTP para `/v1/chat/completions` com tratamento de timeout e *retry* caso o modelo retorne formato invalido.
   - Definir esquema de saida estruturada com **Pydantic** (nivel de severidade, acao recomendada para LED/buzzer, justificativa tecnica).
   - Implementar **Function Calling** mapeando ferramentas como `set_led_state` e `set_buzzer` para callbacks recebidos do `hardware.py`.
3. **Engenharia de Prompt:** Ajustar o *system prompt* para diferenciar eventos isolados de riscos combinados (ex.: gas elevado + operador proximo = severidade alta).
4. **Analise de Limites:** Registrar casos de falha/alucinacao e latencia media (tokens/s e tempo por inferencia) para constar no relatorio final.

## Entregaveis
1. **Servico SLM Configurado na Placa:** `llama-server` ativo localmente em 4-bit (porta `8080`) com script ou configuracao `systemd` documentada.
2. **Codigo de Inferencia (`inference.py`):**
   - Implementacao completa com validacao Pydantic (`SafetyAssessment`), *Function Calling* acionando `set_led_state` e `set_buzzer`, e mecanismo de *retry*/fallback em caso de resposta invalida.
   - *(Se aplicavel)* Modulo/base RAG em `sqlite-vec` integrado ao fluxo de consulta.
3. **Documentacao de Prompt e Modelo:**
   - Justificativa da escolha do modelo (tamanho, quantizacao e uso de RAM dentro do orcamento da placa).
   - *System prompt* final e esquemas JSON/ferramentas utilizados.
4. **Relato de Benchmark e Falhas:** Tabela ou log com latencia media de inferencia, tokens/s e exemplos reais de casos de erro/inconsistencia observados nos testes.
