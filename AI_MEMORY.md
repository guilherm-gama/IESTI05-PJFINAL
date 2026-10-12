# Memória de Contexto do Agente de IA

> **⚠️ INSTRUÇÕES PARA A IA (Agente):** 
> 1. **Ao iniciar um novo chat:** Leia este documento para recuperar imediatamente o contexto do projeto, os requisitos do edital, o mapa do repositório e o status técnico atual.
> 2. **Ao ser solicitado para atualizar a memória:** Preserve **SEMPRE** a estrutura abaixo.
> 3. **Regra de Alteração de Status:** A seção "Status Técnico Atual" reflete a fase e o progresso em tempo real. **Toda alteração de status técnico deve primeiro ser notificada ao usuário e aprovada por ele** antes de ser gravada no arquivo.
> 4. **Regra de Retenção de Histórico:** O registro de atividades e sessões passadas (no final deste arquivo) é **APPEND-ONLY**. Apenas adicione novas sessões. **Nunca apague o contexto, o histórico ou as decisões tomadas em chats anteriores.**
> 5. **Links Clicáveis:** Sempre referencie arquivos e diretórios usando links no padrão markdown com o esquema `file:///`.

---

## 📌 Contexto Permanente (Princípios e Arquitetura)
*Estas diretrizes são fixas e norteiam o projeto até a entrega final.*
- **Disciplina / Projeto:** IESTI05 - Edge AI Engineering (Part 1 - Final Project).
- **Título do Projeto:** Célula de Inspeção e Roteamento de Qualidade com Política Dinâmica.
- **Data Limite de Entrega:** 22 de Outubro de 2026 às 23:59 (Submissão via Moodle em pacote `.zip`).
- **Hardware Alvo:** **Arduino UNO Q** (*Dual-Brain Architecture*):
  - **Processador de Aplicação:** Qualcomm Dragonwing QRB2210 rodando Debian Linux (Visão Computacional, Motor de Decisão LAYA, Servidor Web Flask de Telemetria).
  - **Microcontrolador em Tempo Real:** STMicroelectronics STM32U585 MCU (Controle de sinal PWM do microsservo SG90, temporização determinística e LEDs de status).
  - **Periféricos:** Câmera oficial conectada ao barramento do UNO Q + Microsservo SG90 para desvio de peças.
- **Estratégia de Bancada:**
  - **Plano A (Mecânico - Prioritário):** Rampa inclinada por gravidade (papelão/acrílico/canaleta plástica) com cancela mecânica controlada por servo.
  - **Plano B (Contingência / Simulação por Tela):** Câmera apontada para monitor/tablet deitado exibindo vídeo em loop de esteira de peças passando.
- **Arquitetura em Três Camadas:**
  1. **Percepção (Edge Vision):** Câmera -> Inferência local TFLite (`YOLOv8n-INT8` ou `MobileNetV3`) detectando classes de integridade (`peca_ok`, `defeito_leve`, `defeito_grave`).
  2. **Cognição / Decisão (LAYA local no Linux):** Motor de decisão rápida (*System One Model*, baseado em ModernBERT/mmBERT ~421M parâmetros, `convaiinnovations/laya`). Recebe JSON de estado com contexto da peça e critérios do lote e retorna ação calibrada (`APROVADO`, `RETRABALHO`, `DESCARTE`) com distribuição de probabilidades em milissegundos.
  3. **Atuação Física (STM32U585):** Comunicação Linux -> MCU via serial/App Lab; acionamento imediato do servomotor da cancela e sinalização luminosa.
- **Critérios Obrigatórios do Edital:**
  - Taxa de processamento da câmera: **FPS $\ge 0.5$** (meta no UNO Q: 3 a 5 FPS).
  - Acurácia do modelo de visão no test set: **$\ge 70\%$**.
  - Quantização obrigatória em **INT8** (TensorFlow Lite).
  - Feedback visual no dashboard com bounding box, rótulo, confiança e decisão LAYA.
  - Monitoramento de recursos de hardware em tempo real (FPS e % de CPU).
  - Relatório Técnico (40% da nota) e Vídeo de Demonstração (40% da nota).

---

## 🚀 Status Técnico Atual (Foco da Sprint)
*Reflete exatamente onde o projeto está no momento presente.*
- **Fase Atual:** Protótipo Beta SIL (*Software-in-the-Loop*) Concluído e Validado localmente.
- **Status do Protótipo Beta:** ✅ **100% OPERACIONAL**.
  - Servidor Flask ([app.py](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/app.py)) integrado ao modelo oficial LAYA (`convaiinnovations/laya`).
  - Painel web ([templates/index.html](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/templates/index.html)) com visualização de streaming, métricas em tempo real (FPS, uso de CPU), distribuição de probabilidades do LAYA e emulação física do servomotor STM32 via classe mock.
  - Ajuste de cores/tema e validação de acesso remoto via rede local para testes e apresentação preliminar.
- **Documentação de Projeto:** ✅ Consolidada em [ROTEIRO_PROJETO.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/ROTEIRO_PROJETO.md) e [GUIA_VERSAO_BETA.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/GUIA_VERSAO_BETA.md).
- **Próximos Passos Imediatos (Sprint 10 a 15/10):**
  - **Frente Hardware (Pessoa 1):** Montagem física da rampa/bancada mecânica de testes ou gravação do vídeo de contingência da esteira; sketch inicial em C++ para acionamento do SG90 no STM32U585.
  - **Frente Visão (Pessoa 2):** Coleta das amostras de teste (ex: tampinhas PET boas e com defeitos), anotação no Roboflow e treinamento do YOLOv8n no Colab com quantização INT8 `.tflite`.
  - **Frente Embarcada (Pessoa 3):** Configuração do ambiente Debian no Arduino UNO Q real e adaptação do pipeline do [app.py](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/app.py) para recepção da câmera oficial e comunicação serial interna com o STM32.
  - **Frente Documentação (Pessoa 4):** Estruturação do esqueleto do Relatório Técnico e roteirização do vídeo de apresentação.

---

## 🗺️ Mapa Rápido do Repositório
*Navegação rápida para os arquivos críticos do projeto:*
- **Memória de Contexto do Agente:** [AI_MEMORY.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/AI_MEMORY.md).
- **Roteiro Completo do Projeto:** [ROTEIRO_PROJETO.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/ROTEIRO_PROJETO.md) (arquitetura, divisões de equipe, cronograma e checklist).
- **Guia do Protótipo Beta SIL:** [GUIA_VERSAO_BETA.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/GUIA_VERSAO_BETA.md) (passo a passo de execução local).
- **Código da Aplicação Beta:**
  - Aplicação Flask / LAYA / Mock STM32: [prototipo_beta/app.py](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/app.py).
  - Interface Dashboard HTML: [prototipo_beta/templates/index.html](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/templates/index.html).
  - Ambiente Virtual de Dependências: [prototipo_beta/venv/](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/venv).

---

## 👥 Divisão de Funções da Equipe (4 Pessoas)
*Alinhamento das responsabilidades conforme ROTEIRO_PROJETO.md:*
- **👤 Pessoa 1: Hardware, Bancada e Controle Físico (Mecânica & STM32)**
  - Construção da bancada (rampa de gravidade, suporte da câmera e cancela com SG90).
  - Sketch C++ no STM32U585 para acionamento determinístico e LEDs de status.
  - Protocolo de comunicação serial interna entre Linux (QRB2210) e STM32.
  - Garantia do Plano B (vídeo de looping da esteira).
- **👤 Pessoa 2: Visão Computacional e Dataset (Computer Vision Lead)**
  - Coleta das fotos dos objetos de teste e upload no Roboflow.
  - Anotação das bounding boxes (`peca_ok`, `defeito_leve`, `defeito_grave`) e Data Augmentation.
  - Treinamento no Google Colab, quantização INT8 `.tflite` e garantia de acurácia $\ge 70\%$.
- **👤 Pessoa 3: Integração de Software, LAYA e Interface Web (Software Lead)**
  - Script Python de inferência embarcada no Linux do Arduino UNO Q.
  - Pipeline: Câmera -> TFLite INT8 -> Montagem do JSON de estado -> Decisão LAYA.
  - Painel web local em Flask com vídeo, telemetria (FPS, CPU) e veredito do LAYA.
  - Envio de sinais de comando para o sketch do STM32 via serial.
- **👤 Pessoa 4: Documentação Técnica, Métricas e Demonstração em Vídeo (QA & Delivery)**
  - Redação do Relatório Técnico conforme normas do edital (40% da nota).
  - Coleta e tabulação de métricas (FPS, tempo de inferência vs decisão, matriz de confusão).
  - Gravação e edição dos vídeos (Apresentação técnica de 10 min + Demonstração prática de 5 min).
  - Montagem do pacote final `.zip` para envio no Moodle até 22/10.

---

## 🧪 Checklist de Sucesso e Requisitos do Edital
- [x] Definição de tema e arquitetura compatível com edital e hardware Arduino UNO Q.
- [x] Protótipo preliminar de demonstração (Software-in-the-Loop) funcionando no computador.
- [ ] Bancada física de testes (ou vídeo da esteira) construída e validada.
- [ ] Dataset coletado, anotado no Roboflow e treinado com acurácia $\ge 70\%$.
- [ ] Modelo de visão quantizado em INT8 (.tflite) rodando com FPS $\ge 0.5$ no UNO Q.
- [ ] Pipeline completo integrado com motor de decisão LAYA e atuação via servo STM32.
- [ ] Dashboard web local exibindo feed, bounding boxes, probabilidades e uso de CPU/FPS.
- [ ] Relatório Técnico final em PDF concluído e revisado.
- [ ] Vídeos de apresentação (10 min) e demonstração prática (5 min) gravados.
- [ ] Pacote final `.zip` submetido no Moodle antes do prazo limite (22/10 às 23:59).

---

## 📅 Log Histórico de Atividades e Sessões (APPEND-ONLY)

### Sessão: 09 de Outubro de 2026
*ID da Sessão:* [`af1f95d2-8847-4728-ac46-825ceec1a3b4`](conversation://af1f95d2-8847-4728-ac46-825ceec1a3b4)  
**Resumo de Atividades:**
1. **Concepção do Projeto Final:** Análise do edital de IA em Dispositivos de Borda (IESTI05) e das características do hardware selecionado (Arduino UNO Q com Qualcomm QRB2210 + STM32U585).
2. **Definição Arquitetural:** Escolha da proposta de *Célula de Inspeção e Roteamento de Qualidade com Política Dinâmica*, combinando Visão Computacional (detecção de defeitos) e o modelo *System One* **LAYA** (`convaiinnovations/laya`) para tomada de decisão calibrada em JSON.
3. **Elaboração do Roteiro e Guia:**
   - Criação de [ROTEIRO_PROJETO.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/ROTEIRO_PROJETO.md) contendo o plano de bancada (Plano A/B), divisão de funções para a equipe de 4 pessoas, cronograma até 22/10 e critérios do edital.
   - Criação de [GUIA_VERSAO_BETA.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/GUIA_VERSAO_BETA.md) com instruções para montar um ambiente de simulação Software-in-the-Loop (SIL) no PC antes do hardware físico.
4. **Construção do Protótipo Beta:**
   - Criação da pasta [prototipo_beta/](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta) e configuração do ambiente virtual Python (`venv`).
   - Desenvolvimento de [app.py](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/app.py) com carregamento real do modelo LAYA, definição do schema de decisão de manufatura (`APROVADO`, `RETRABALHO`, `DESCARTE`) e classe `STM32Mock` para controle de servo.
   - Criação do dashboard web [templates/index.html](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/templates/index.html) exibindo stream, telemetria (FPS e CPU), probabilidades do LAYA e ângulo de atuação física da cancela.
5. **Polimento e Testes de Apresentação:**
   - Correção do contraste visual (modo escuro/letras escuras no dashboard).
   - Configuração de acesso externo na rede local para teste da interface em outro computador.
   - Fornecimento de textos descritivos e orientações para gravação de vídeo/apresentação ao professor.

**Próximos passos identificados:**
- [ ] Iniciar a coleta e catalogação do dataset de peças no Roboflow.
- [ ] Montar a estrutura da rampa mecânica e testar o microsservo SG90.
- [ ] Validar a instalação e execução do modelo LAYA no ambiente Linux do Arduino UNO Q.

---

### Sessão: 12 de Outubro de 2026
*ID da Sessão:* [`e6ac14c5-9d81-4b53-8330-e9e3f2381bd4`](conversation://e6ac14c5-9d81-4b53-8330-e9e3f2381bd4)  
**Resumo de Atividades:**
1. **Auditoria e Rastreamento de Sessões:**
   - Leitura e análise dos logs de transcrição em `~/.gemini/antigravity-cli/brain/`.
   - Constatação de que não houve sessões registradas no dia 10/10/2026 (sábado) e localização precisa da sessão em que o protótipo do projeto final foi construído (09/10/2026 das 14:49 às 17:36 BRT, ID `af1f95d2-8847-4728-ac46-825ceec1a3b4`).
2. **Criação da Memória Permanente de Contexto:**
   - Leitura do modelo de governança e documentação de contexto em `\\wsl.localhost\Ubuntu-24.04\home\guilhermegama\projetos\v2xSRA\AI_MEMORY.md`.
   - Criação deste documento [AI_MEMORY.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/AI_MEMORY.md) no diretório local, adaptando com fidelidade a estrutura de governança (Princípios permanentes, Status técnico da sprint com aprovação prévia, Mapa rápido do repositório, Divisão de papéis da equipe, Checklist do edital e Log histórico append-only de sessões).
3. **Validação do Modelo LAYA e Hardware:**
   - Validação da execução e inferência real do modelo LAYA (`convaiinnovations/laya`) no ambiente local (`prototipo_beta/venv`).
   - Análise de hardware comprovando compatibilidade total simultânea da câmera (MIPI-CSI no Qualcomm QRB2210) e do microsservo SG90 (pinos 5V, GND e D9 PWM no STM32U585) no Arduino UNO Q, sem necessidade de shields adicionais.
4. **Versionamento e Publicação no GitHub:**
   - Criação dos arquivos [.gitignore](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/.gitignore), [requirements.txt](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/requirements.txt) e [README.md](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/README.md).
   - Inicialização do repositório Git local na branch `main`, vinculação ao repositório remoto `git@github.com:guilherm-gama/IESTI05-PJFINAL.git` e realização do primeiro `git push` com sucesso.

**Próximos passos (A iniciar na próxima sessão):**
- [ ] Convidar os demais membros da equipe como colaboradores no repositório GitHub (`Settings` -> `Collaborators`).
- [ ] Definir o conjunto físico de objetos para teste (ex: tampinhas PET) e dar início à captura de fotos para o dataset no Roboflow.
- [ ] Criar o sketch C++ para o STM32U585 controlando as posições do microsservo SG90 (0°, -45°, +45°, 90°).
- [ ] Preparar a migração do pipeline do [app.py](file:///home/guilhermegama/faculdade/IESTI05/ProjetoFinal/prototipo_beta/app.py) para o hardware do Arduino UNO Q.
