# Guia de Implementação e Execução: Versão Beta (SIL)

**Projeto:** Célula de Inspeção e Roteamento de Qualidade com Política Dinâmica  
**Objetivo:** Configuração e execução da simulação preliminar *Software-in-the-Loop* (SIL), validando a arquitetura completa (Visão Computacional, Modelo de Decisão LAYA e Atuação de Hardware) em qualquer sistema operacional antes do deploy em hardware embarcado (Arduino UNO Q).  
**Tempo estimado de configuração:** 15 a 30 minutos.

---

## 1. Visão Geral da Versão Beta

Na fase de simulação SIL, o ambiente computacional padrão substitui temporariamente os periféricos físicos do dispositivo de borda:
* **Entrada de Vídeo:** Webcam local, arquivo de vídeo em looping (`video_teste.mp4`) ou gerador sintético de esteira automatizado.
* **Processamento (Visão + LAYA):** Pipeline Python em execução local (código compatível com o ambiente Debian Linux do SoC Qualcomm QRB2210).
* **Atuador Físico (STM32):** Camada de emulação (*Mock*) que replica o comportamento determinístico do microcontrolador STM32U585 e do servomotor SG90.
* **Apresentação:** Dashboard web em **Flask** acessível no navegador (`http://localhost:5000`).

```text
[ Câmera / Vídeo em Loop / Gerador Sintético ]
                     │
                     ▼
  [ Pipeline de Visão: OpenCV + TFLite/YOLO ]
                     │
                     ▼ (Gera estado JSON contextual)
    [ Motor de Decisão LAYA (Local) ]
                     │
                     ▼ (Despacho de comando de ação)
      [ Mock STM32 + Dashboard Web Flask ]
```

---

## 2. Pré-requisitos do Sistema

* **Python:** Versão 3.10 ou superior.
* **Gerenciador de Pacotes:** `pip` atualizado.
* **Git:** Para clonagem e versionamento do repositório.
* **Conexão de Rede:** Apenas na primeira execução, para download automático das dependências e dos pesos do modelo LAYA (`convaiinnovations/laya`).

---

## 3. Configuração do Ambiente Virtual (Multiplataforma)

### Opção A: Linux e macOS (Terminal Bash / Zsh)

```bash
# 1. Navegue até o diretório do protótipo
cd prototipo_beta

# 2. Crie o ambiente virtual isolado
python3 -m venv venv

# 3. Ative o ambiente virtual
source venv/bin/activate

# 4. Atualize o pip e instale as dependências
pip install --upgrade pip
pip install -r requirements.txt
```

### Opção B: Windows (PowerShell)

```powershell
# 1. Navegue até o diretório do protótipo
cd prototipo_beta

# 2. Crie o ambiente virtual isolado
python -m venv venv

# 3. Ative o ambiente virtual
.\venv\Scripts\Activate.ps1

# 4. Atualize o pip e instale as dependências
pip install --upgrade pip
pip install -r requirements.txt
```

> **Nota:** Caso o PowerShell restrinja a ativação de scripts, execute antes:  
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

---

## 4. Fonte de Vídeo para os Testes

O script suporta três métodos de entrada de imagem:

1. **Arquivo de Vídeo em Loop (Recomendado para bancada de testes):**
   * Posicione um vídeo curto gravado em formato MP4 na pasta `prototipo_beta/` com o nome `video_teste.mp4`.
   * O sistema executará o vídeo em repetição contínua, simulando a esteira industrial.
2. **Câmera Local / Webcam:**
   * No arquivo `app.py`, ajuste a variável `VIDEO_SOURCE = 0` para capturar diretamente da webcam integrada ou conectada via USB.
3. **Gerador Sintético de Imagem:**
   * Caso nenhum arquivo ou câmera seja detectado, o próprio script gera frames sintéticos contínuos representando uma esteira em movimento.

---

## 5. Estrutura dos Componentes do Protótipo

A aplicação localizada em `prototipo_beta/` é composta por:

* **`app.py`:**
  * **Carregamento Cognitivo:** Inicialização e execução do modelo LAYA (`convaiinnovations/laya`) para tomada de decisão em lote baseada em JSON.
  * **Thread Assíncrona de Decisão:** O processamento da inferência do LAYA é executado em segundo plano (`threading.Thread`) para manter alta taxa de quadros (FPS) no streaming de vídeo.
  * **Classe STM32Mock:** Emula as posições angulares da cancela mecânica (0° para Aprovado, 45° para Retrabalho e 90° para Descarte) e os tempos de sinal PWM em microssegundos (1000 µs a 2000 µs).
  * **Servidor de Telemetria:** Endpoints `/video_feed` (streaming MJPEG) e `/telemetria` (dados JSON com FPS, % de uso de CPU, estado da peça e probabilidades).
* **`templates/index.html`:**
  * Interface visual baseada em Bootstrap com visualização do feed em tempo real, painel de métricas operacionais, distribuição de probabilidades calculada pelo LAYA e status de atuação da borda.

---

## 6. Como Executar a Aplicação

Com o ambiente virtual ativado no diretório `prototipo_beta/`:

```bash
python app.py
```

Abra o navegador e acesse:  
**`http://localhost:5000`**

### Acesso Remoto pela Rede Local
Para acessar a interface a partir de outro dispositivo (celular, tablet ou outro computador) na mesma rede:
1. Obtenha o endereço IP local da máquina que executa o servidor (via `ip addr` no Linux ou `ipconfig` no Windows).
2. No dispositivo remoto, acesse no navegador: `http://<IP_DA_MAQUINA>:5000`.

---

## 7. Roteiro de Demonstração e Validação Técnica

Ao demonstrar a aplicação para avaliação ou auditoria técnica:

1. **Apresentação da Arquitetura (Visão Geral):**
   * Destacar a divisão em três camadas: Percepção (Visão Computacional), Cognição Rápida (Modelo LAYA em formato *System One*) e Atuação Determinística (Controle físico via microcontrolador).
2. **Validação do Fluxo Operacional:**
   * Apresentar o feed em tempo real com caixas delimitadoras e classes de defeito (`peça_conforme`, `defeito_superficial`, `defeito_estrutural`).
   * Demonstrar como o estado da peça é empacotado em JSON e consumido pelo motor LAYA.
   * Evidenciar a distribuição calibrada de probabilidades e a latência de tomada de decisão (em milissegundos).
3. **Validação da Camada de Atuação:**
   * Mostrar a resposta instantânea da cancela virtual (`STM32Mock`), comprovando o desvio de peças para os canais corretos (Aprovação, Retrabalho ou Descarte/Sucata).
4. **Transição para Hardware Embarcado:**
   * Enfatizar que a lógica do `app.py` é diretamente transferível para a partição Debian Linux do Arduino UNO Q, substituindo o mock pela comunicação serial direta com o firmware do STM32U585.
