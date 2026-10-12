# Célula de Inspeção e Roteamento de Qualidade com Política Dinâmica

> **Sistemas de Machine Learning em Borda (Edge AI)**  
> **Plataforma:** Arduino UNO Q (Qualcomm Dragonwing QRB2210 + STM32U585) + Câmera + Servomotor SG90  
> **Motor de Decisão:** LAYA (*System One Decision Model*, `convaiinnovations/laya`)  

---

## Visão Geral do Projeto

Este projeto implementa uma **célula automatizada de controle de qualidade e triagem de peças em borda (Edge AI)** voltada a ambientes industriais. O sistema captura imagens em tempo real de peças em trânsito por uma estação de testes, identifica anomalias visuais, processa o contexto de conformidade por meio do modelo de decisão calibrada **LAYA** e aciona atuadores físicos para classificação mecânica determinística.

### Arquitetura em Três Camadas (Dual-Brain)

1. **Percepção (Edge Vision):**
   - Execução no ambiente Linux (Debian) do processador de aplicação Qualcomm QRB2210.
   - Inferência leve via TensorFlow Lite INT8 (`YOLOv8n` ou `MobileNetV3`) detectando classes de integridade (`peca_ok`, `defeito_leve`, `defeito_grave`).
2. **Cognição e Decisão (LAYA):**
   - Modelo *System One* baseado na arquitetura ModernBERT/mmBERT (~421M parâmetros).
   - Recebe o estado contextual da peça em formato JSON estruturado e retorna decisões calibradas em milissegundos (`APROVADO`, `RETRABALHO`, `DESCARTE`) com distribuição de probabilidades por ação.
3. **Atuação Determinística (STM32U585):**
   - Microcontrolador ARM Cortex-M33 em tempo real gerenciando temporização determinística, controle PWM do microsservo SG90 (posicionamento da cancela de triagem) e sinalização de status.

---

## Estrutura do Repositório

```text
├── ROTEIRO_PROJETO.md       # Especificação técnica completa, arquitetura e cronograma
├── GUIA_VERSAO_BETA.md      # Guia passo a passo de desenvolvimento do protótipo SIL
├── README.md                # Apresentação do projeto e instruções de execução
└── prototipo_beta/          # Protótipo preliminar Software-in-the-Loop (SIL)
    ├── app.py               # Servidor Flask com inferência LAYA e Mock STM32
    ├── requirements.txt     # Dependências Python essenciais
    └── templates/
        └── index.html       # Dashboard web com telemetria (FPS, CPU) e stream
```

---

## Execução do Protótipo Beta (SIL)

O protótipo permite validar a pipeline completa de software, inferência cognitiva e telemetria web em ambiente de simulação antes do deploy no hardware físico:

```bash
# 1. Acesse o diretório do protótipo
cd prototipo_beta

# 2. Configure e ative o ambiente virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Inicie o servidor
python app.py
```

Acesse a interface no navegador em: **`http://localhost:5000`**.
