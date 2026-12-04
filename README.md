# Edge Safety Co-Pilot (IESTI05 - Projeto Final Parte 2)

Sistema embarcado de monitoramento e seguranca industrial/laboratorial 100% offline, executado no **Arduino UNO Q** (arquitetura hibrida MPU Linux Qualcomm + MCU STM32U585/Zephyr).

## Visao Geral

O projeto substitui regras rigidas (`if/else`) por raciocinio contextual local usando um Small Language Model (SLM) quantizado em 4-bit via `llama.cpp`:
1. **MCU (STM32):** Leitura continua de sensores fisicos (Gas/Fumaca MQ-2 e Presenca/Proximidade HC-SR04 ou PIR) e controle de atuadores (LEDs de status e Buzzer ativo 5V).
2. **MPU (Linux):** O servidor `llama-server` processa a telemetria combinada, aplica *Function Calling* com saida estruturada (JSON Schema / Pydantic) para acionar alertas e gera pareceres tecnicos em linguagem natural.

## Estrutura do Repositorio

```text
.
├── README.md
├── requirements.txt
├── config.yaml              # Parametros de pinos, limiares e endpoint do SLM
├── hardware.py              # Interface com o MCU via Bridge RPC
├── inference.py             # Cliente SLM, Function Calling e validacao JSON
├── main.py                  # Loop principal, logging e dashboard/terminal
├── utils.py                 # Funcoes auxiliares e metricas
├── sketch/                  # Firmware Zephyr/Arduino para o STM32
├── data/                    # Logs CSV/JSON gerados em execucao
├── tests/                   # Testes unitarios e de integracao
├── docs/
│   └── guias_membros/       # Guias individuais de divisao de tarefas
└── refs_labs/               # Codigos base reaproveitados dos laboratorios
```

## Divisao da Equipe

Os detalhes, arquivos de referencia e checklists de cada integrante estao em `docs/guias_membros/`:

- **Igor** — Hardware, Protoboard & Firmware MCU: [IGOR_HARDWARE_MCU.md](docs/guias_membros/IGOR_HARDWARE_MCU.md)
- **Guilherme** — Motor de IA, Prompts & Function Calling: [GUILHERME_SLM_INFERENCE.md](docs/guias_membros/GUILHERME_SLM_INFERENCE.md)
- **Jonny** — Integracao Python, Logging & Interface: [JONNY_INTEGRACAO_INTERFACE.md](docs/guias_membros/JONNY_INTEGRACAO_INTERFACE.md)
- **Diogo** — Validacao, Documentacao PDF & Video: [DIOGO_VALIDACAO_DOCS_VIDEO.md](docs/guias_membros/DIOGO_VALIDACAO_DOCS_VIDEO.md)

## Referencias dos Laboratorios (`refs_labs/`)

Para acelerar o desenvolvimento, a pasta `refs_labs/` contem implementacoes ja testadas no Arduino UNO Q:
- `refs_labs/lab11_json/`: Cliente Python para `llama-server` com JSON estrito.
- `refs_labs/lab12_agent/`: Exemplo de agente com *Tool/Function Calling* acionando atuadores no MCU.
- `refs_labs/lab13_dual_brain/`: Projeto completo Dual-Brain (Bridge RPC + Flask + `sketch.ino` + configuracao `systemd`).
- `refs_labs/lab14_rag/`: Pipeline RAG local com `sqlite-vec` (opcional para consulta a normas de seguranca).
- `refs_labs/pdf_compiler/`: Script WeasyPrint para gerar os PDFs finais a partir de Markdown.

## Setup Rapido (na placa Arduino UNO Q)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Certifique-se de que o servico `llama-server` esteja ativo na porta configurada em `config.yaml` antes de iniciar `python main.py`.
