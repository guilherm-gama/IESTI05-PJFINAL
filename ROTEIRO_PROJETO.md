# Célula de Inspeção e Roteamento de Qualidade com Política Dinâmica
**Curso:** IESTI05 - Edge AI Engineering (Part 1 - Final Project)  
**Hardware:** Arduino UNO Q (Qualcomm Dragonwing QRB2210 + STM32U585) + Câmera + Servomotor  
**Data Limite de Entrega:** 22 de Outubro  

---

## 1. Visão Geral do Projeto

O objetivo é desenvolver uma **célula automatizada de controle de qualidade e triagem de peças em borda (Edge)**. 
O sistema captura imagens de objetos passando por uma estação de teste, identifica defeitos visuais em tempo real, avalia a gravidade e o contexto com um modelo de decisão inteligente (**LAYA**) e atua fisicamente para rotear ou descartar as peças.

### Estratégia de Testes da Bancada:
* **Plano A (Mecânico - Prioritário):** Uma rampa inclinada por gravidade (feita de papelão, acrílico ou canaleta plástica) com uma cancela mecânica acionada por microsservo SG90 conectado aos pinos do Arduino.
* **Plano B (Contingência / Simulação por Tela):** Caso a mecânica emperre ou fique instável, a câmera do Arduino será apontada para um tablet/monitor deitado na mesa exibindo um vídeo em looping de uma esteira com os objetos passando.

---

## 2. O que é o LAYA e como será utilizado?

### O que é o LAYA?
O **LAYA** é um modelo de decisão rápida (*System One Model*) de código aberto, lançado como alternativa aberta e local ao **Jev** (da TypeSafe AI). Ele é baseado na arquitetura **ModernBERT/mmBERT** (~421M parâmetros).
* **O que ele NÃO faz:** Ele não enxerga imagens diretamente (não processa pixels ou vídeo).
* **O que ele FAZ com excelência:** Ele recebe um texto estruturado ou estado em formato **JSON** e toma decisões determinísticas e calibradas em milissegundos (*Choice, Score, Sim/Não*), sem precisar de um LLM pesado e lento.

### Como o LAYA entra no nosso projeto?
O projeto utiliza uma arquitetura híbrida de três camadas que aproveita o poder *dual-brain* do Arduino UNO Q:

1. **Percepção (Visão Computacional no Linux via TFLite):**
   * A câmera filma a peça e o modelo de visão (`YOLOv8n-INT8` ou `MobileNetV3`) detecta se a peça está íntegra ou com defeito (ex: *arranhão*, *furo*, *deformação*).
   * Isso cumpre 100% dos requisitos obrigatórios do edital (FPS $\ge 0.5$, Bounding Boxes, Acurácia $\ge 70\%$).

2. **Cognição / Decisão (LAYA local no Linux):**
   * Em vez de usar um `if/else` engessado no código, a visão empacota o estado da peça em um JSON contextual:
     ```json
     {
       "tipo_objeto": "tampa_garrafa",
       "defeito_detectado": "arranha_superficial",
       "confianca_visao": 0.88,
       "lote_atual": "linha_premium",
       "criterio_tolerancia": "moderado"
     }
     ```
   * O LAYA avalia o contexto e retorna a decisão estruturada:
     * `APROVADO` (vai para embalagem)
     * `RETRABALHO` (desvio para limpeza/polimento)
     * `DESCARTE` (rejeição total / sucata)

3. **Atuação Física (MCU STM32U585 do Arduino):**
   * O Linux envia o comando para o microcontrolador STM32, que aciona o servomotor instantaneamente para abrir a comporta correta.

---

## 3. Divisão de Funções da Equipe (4 Pessoas)

### 👤 Pessoa 1: Hardware, Bancada e Controle Físico (Mecânica & STM32)
* **Responsabilidades:**
  1. Construir a bancada mecânica de testes: rampa de gravidade, suporte estável para a câmera do Arduino e suporte para o microsservo (cancela).
  2. Desenvolver o código/sketch C++ no STM32U585 do Arduino UNO Q para controlar o servomotor (posições: Aprovado / Descarte) e LEDs de status (Verde / Vermelho).
  3. Estabelecer a comunicação interna entre o Linux e o STM32 (via App Lab / porta serial interna).
  4. **Garantir o Plano B:** Gravar um vídeo nítido de 1 minuto em looping das peças caso a rampa física apresente problemas antes da entrega.

### 👤 Pessoa 2: Visão Computacional e Dataset (Computer Vision Lead)
* **Responsabilidades:**
  1. Selecionar os objetos de teste (sugestão: tampinhas de garrafa PET – normais, amassadas, riscadas e cortadas).
  2. Coletar fotos na própria iluminação da bancada e subir no **Roboflow**.
  3. Fazer as anotações das *bounding boxes* (classes: `peca_ok`, `defeito_leve`, `defeito_grave`) e aplicar *Data Augmentation*.
  4. Treinar o modelo leve (`YOLOv8n` ou `MobileNetV3`) no Google Colab, quantizar para **TensorFlow Lite (INT8)** e garantir os critérios do edital: acurácia $\ge 70\%$.

### 👤 Pessoa 3: Integração de Software, LAYA e Interface Web (Software Lead)
* **Responsabilidades:**
  1. Escrever o script Python principal no ambiente Debian Linux do Arduino UNO Q.
  2. Implementar a pipeline: leitura da câmera $\rightarrow$ inferência do modelo TFLite $\rightarrow$ montagem do JSON de estado.
  3. Instalar e rodar o modelo **LAYA** localmente para processar as decisões com baixa latência.
  4. Criar o painel web local em **Flask**: exibir o streaming da câmera com caixas delimitadoras, métricas do sistema (FPS, uso de CPU) e o veredito do LAYA em tempo real.
  5. Enviar o comando final de decisão para o sketch do STM32 (Pessoa 1).

### 👤 Pessoa 4: Documentação Técnica, Métricas e Demonstração em Vídeo (QA & Delivery)
* **Responsabilidades:**
  1. **Redigir o Relatório Técnico (40% da nota):** Estruturar o documento conforme o edital (introdução, arquitetura do sistema, metodologia de treino, otimização INT8, desafios e conclusões).
  2. Coletar e tabular métricas de desempenho para os gráficos do relatório (FPS medido, tempo de inferência da visão vs tempo de decisão do LAYA, acurácia no test set).
  3. Roteirizar, gravar e editar os vídeos exigidos:
     * **Apresentação Técnica (sugestão: 10 min):** Slides e explicação da arquitetura.
     * **Demonstração Prática (sugestão: 5 min):** Operação ao vivo da bancada com o Arduino UNO Q em ação.
  4. Montar o pacote final `.zip` (`teamX_nome_projeto.zip`) com código limpo, modelos e documentos para submissão no Moodle.

---

## 4. Cronograma de Execução (Até 22 de Outubro)

| Período | Meta Principal | Responsáveis |
| :--- | :--- | :--- |
| **Dias 10 a 12/10** | • Montagem da bancada física (ou preparação do vídeo da esteira)<br>• Coleta e anotação do dataset no Roboflow | Pessoa 1<br>Pessoa 2 |
| **Dias 13 a 15/10** | • Treinamento do modelo no Colab e exportação INT8 `.tflite`<br>• Teste do LAYA no Linux do Arduino UNO Q<br>• Código C++ do servo no STM32 | Pessoa 2<br>Pessoa 3<br>Pessoa 1 |
| **Dias 16 a 18/10** | • Integração ponta a ponta (Câmera $\rightarrow$ TFLite $\rightarrow$ LAYA $\rightarrow$ Servo)<br>• Dashboard Flask com telemetria (FPS, CPU) | Pessoa 3<br>Pessoa 1 |
| **Dias 19 a 20/10** | • Gravação e edição dos vídeos (Apresentação de 10 min + Demo de 5 min)<br>• Redação final do Relatório Técnico | Pessoa 4<br>Toda a equipe |
| **Dias 21 a 22/10** | • Testes finais de estresse e conferência dos critérios do edital<br>• Empacotamento do ZIP e submissão no Moodle (até 23:59) | Toda a equipe |

---

## 5. Checklist de Sucesso dos Requisitos do Edital

- [ ] Câmera processando em tempo real com FPS $\ge 0.5$ (Meta no UNO Q: 3 a 5 FPS).
- [ ] Acurácia do modelo de visão no conjunto de testes $\ge 70\%$.
- [ ] Quantização INT8 aplicada no modelo TFLite.
- [ ] Feedback visual no dashboard: Bounding box, rótulo de classe, confiança e decisão do LAYA.
- [ ] Monitoramento de recursos: Exibição de FPS e uso de CPU.
- [ ] Relatório técnico em PDF completo (40% da nota).
- [ ] Vídeo de demonstração funcionando gravado (40% da nota).
