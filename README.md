# Célula de Inspeção e Roteamento de Qualidade com Política Dinâmica
> **IESTI05 - Edge AI Engineering (Part 1 - Final Project)**  
> **Plataforma:** Arduino UNO Q (Qualcomm Dragonwing QRB2210 + STM32U585) + Câmera + Servomotor SG90  
> **Modelo Cognitivo:** LAYA (*System One Decision Model*, `convaiinnovations/laya`)  

---

## 📌 Visão Geral do Projeto
Este projeto desenvolve uma **célula automatizada de controle de qualidade e triagem de peças em borda (Edge AI)**. O sistema captura imagens em tempo real de peças em trânsito por uma estação de testes, detecta anomalias e defeitos visuais, avalia o contexto de fabricação com o modelo de decisão calibrada **LAYA** e aciona atuadores físicos para classificação mecânica em tempo real.

### Arquitetura em Três Camadas (Dual-Brain)
1. **Percepção (Edge Vision):**
   - Execução no ambiente Linux (Debian) do processador Qualcomm QRB2210.
   - Inferência leve via TFLite INT8 (`YOLOv8n` ou `MobileNetV3`) detectando defeitos (`peca_ok`, `defeito_leve`, `defeito_grave`).
2. **Cognição & Decisão (LAYA):**
   - Modelo *System One* baseado na arquitetura ModernBERT/mmBERT (~421M parâmetros).
   - Recebe o estado contextual da peça em formato JSON e infere ações calibradas em milissegundos (`APROVADO`, `RETRABALHO`, `DESCARTE`) com distribuição probabilística.
3. **Atuação Determinística (STM32U585):**
   - Microcontrolador Cortex-M33 em tempo real gerenciando pulsos PWM para o microsservo SG90 (posicionamento de cancela física) e sinalização luminosa.

---

## 📁 Estrutura do Repositório

```text
├── AI_MEMORY.md             # Memória persistente de contexto e governança do projeto
├── ROTEIRO_PROJETO.md       # Roteiro completo, divisões de equipe (4 pessoas) e cronograma
├── GUIA_VERSAO_BETA.md      # Guia passo a passo de desenvolvimento do protótipo SIL
├── README.md                # Apresentação do projeto e instruções de uso
└── prototipo_beta/          # Protótipo preliminar Software-in-the-Loop (SIL)
    ├── app.py               # Servidor Flask com inferência LAYA e Mock STM32
    ├── requirements.txt     # Dependências Python essenciais
    └── templates/
        └── index.html       # Dashboard web com telemetria (FPS, CPU) e stream
```

---

## 🚀 Executando o Protótipo Beta (SIL)

O protótipo permite testar todo o pipeline de software e apresentação web antes do deploy na bancada física:

```bash
# 1. Acesse a pasta do protótipo
cd prototipo_beta

# 2. Crie e ative o ambiente virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Inicie o servidor
python app.py
```

Acesse a interface no navegador em: **`http://localhost:5000`**.

---

## 👥 Equipe
* **Pessoa 1:** Hardware, Bancada e Controle Físico (Mecânica & STM32)
* **Pessoa 2:** Visão Computacional e Dataset (Computer Vision Lead)
* **Pessoa 3:** Integração de Software, LAYA e Interface Web (Software Lead)
* **Pessoa 4:** Documentação Técnica, Métricas e Demonstração em Vídeo (QA & Delivery)
