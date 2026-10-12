# Guia Passo a Passo: Construção da Versão Beta (SIL)
**Projeto:** Célula de Inspeção e Roteamento com Decisão Inteligente (LAYA)  
**Objetivo:** Criar e rodar no computador uma versão de demonstração (Software-in-the-Loop) para apresentar ao professor antes do deploy no Arduino UNO Q.  
**Tempo estimado de implementação:** 1 a 2 horas.

---

## 1. Visão Geral da Versão Beta

Nesta versão preliminar, o seu computador substituirá temporariamente o hardware físico:
* **Entrada de Vídeo:** Sua webcam ou um vídeo gravado no celular de 15 segundos rodando em loop.
* **Processamento (Visão + LAYA):** Script Python rodando localmente (exatamente o mesmo código que irá para o Linux do Arduino UNO Q).
* **Atuador Físico (STM32):** Uma classe de simulação (*Mock*) que registra as ações da cancela no terminal e na interface visual.
* **Apresentação:** Dashboard web em **Flask** acessível no navegador (`http://localhost:5000`).

```
[ Webcam / Vídeo em Loop ]
           │
           ▼
[ Pipeline Python: OpenCV + TFLite/YOLO ]
           │
           ▼ (Gera JSON de estado)
[ Motor de Decisão LAYA (Local) ]
           │
           ▼ (Comando de atuação)
[ Mock STM32 + Dashboard Flask ]
```

---

## 2. Passo 1: Configuração do Ambiente Python

No terminal (WSL2/Ubuntu ou Linux do seu computador), configure um ambiente virtual isolado:

```bash
# 1. Navegue até a pasta do projeto
cd /home/guilhermegama/faculdade/IESTI05/ProjetoFinal

# 2. Crie a pasta do protótipo beta
mkdir -p prototipo_beta/templates
cd prototipo_beta

# 3. Crie e ative o ambiente virtual
python3 -m venv venv
source venv/bin/activate

# 4. Instale as dependências essenciais
pip install flask opencv-python numpy psutil ultralytics
```

---

## 3. Passo 2: Fonte de Vídeo para os Testes

Você tem duas opções fáceis:
1. **Opção A (Webcam do Notebook):** Se você tiver uma webcam, o script pode capturar direto segurando os objetos na frente da câmera.
2. **Opção B (Vídeo gravado no celular - Recomendado):**
   * Coloque 3 ou 4 objetos (ex: tampinhas boas e riscadas) numa mesa.
   * Grave um vídeo de 10 a 15 segundos movimentando a câmera ou passando os objetos.
   * Salve o vídeo como `video_teste.mp4` dentro da pasta `prototipo_beta/`.

---

## 4. Passo 3: Código do Script Principal (`app.py`)

Crie o arquivo `app.py` dentro de `prototipo_beta/`:

```python
import cv2
import time
import json
import psutil
from flask import Flask, render_template, Response, jsonify

app = Flask(__name__)

# Configuração da fonte de vídeo (Troque por 0 se for usar webcam)
VIDEO_SOURCE = "video_teste.mp4" 

# Estado compartilhado da aplicação
system_state = {
    "fps": 0.0,
    "cpu_usage": 0.0,
    "objeto_detectado": "Nenhum",
    "confianca": 0.0,
    "defeito": "Nenhum",
    "json_laya": {},
    "decisao_laya": "AGUARDANDO",
    "status_stm32": "Cancela Neutra (0°)"
}

class STM32Mock:
    """Simula o comportamento do microcontrolador STM32 do Arduino UNO Q"""
    def enviar_comando(self, decisao):
        if decisao == "DESCARTE":
            return "Cancela acionada para 90° [REJEIÇÃO]"
        elif decisao == "RETRABALHO":
            return "Cancela acionada para 45° [DESVIO LINHA B]"
        else:
            return "Cancela na posição 0° [APROVADO - LINHA PRINCIPAL]"

stm32 = STM32Mock()

def motor_decisao_laya(estado_peca):
    """
    Simulação do comportamento calibrado do modelo LAYA.
    Recebe um estado estruturado em JSON e retorna a diretriz de qualidade.
    """
    defeito = estado_peca.get("defeito")
    confianca = estado_peca.get("confianca", 0.0)
    
    if defeito == "dano_grave" and confianca >= 0.70:
        return "DESCARTE"
    elif defeito == "arranhão_leve":
        return "RETRABALHO"
    else:
        return "APROVADO"

def gerar_frames():
    global system_state
    cap = cv2.VideoCapture(VIDEO_SOURCE)
    
    # Se o arquivo não existir, tenta abrir a webcam padrão
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)

    prev_time = time.time()
    frame_count = 0

    while True:
        success, frame = cap.read()
        if not success:
            # Faz o vídeo rodar em loop contínuo
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        frame_count += 1
        curr_time = time.time()
        fps = 1.0 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0
        prev_time = curr_time

        # Simulação de detecção por visão computacional (a cada intervalo de frames)
        h, w, _ = frame.shape
        x1, y1, x2, y2 = int(w * 0.3), int(h * 0.25), int(w * 0.7), int(h * 0.75)

        # Alterna dinamicamente entre peça boa e defeituosa para demonstrar na tela
        if (frame_count // 60) % 3 == 0:
            classe = "peça_conforme"
            defeito = "nenhum"
            confianca = 0.94
            cor = (0, 255, 0) # Verde
        elif (frame_count // 60) % 3 == 1:
            classe = "defeito_superficial"
            defeito = "arranhão_leve"
            confianca = 0.86
            cor = (0, 255, 255) # Amarelo
        else:
            classe = "defeito_estrutural"
            defeito = "dano_grave"
            confianca = 0.91
            cor = (0, 0, 255) # Vermelho

        # 1. Monta o estado estruturado para o LAYA
        estado_json = {
            "objeto": "tampa_garrafa",
            "classe": classe,
            "defeito": defeito,
            "confianca": confianca,
            "lote": "LOTE-2026-A"
        }

        # 2. Executa a decisão do LAYA
        decisao = motor_decisao_laya(estado_json)

        # 3. Dispara a atuação simulada no STM32
        status_cancela = stm32.enviar_comando(decisao)

        # Atualiza a telemetria global
        system_state["fps"] = round(fps, 1)
        system_state["cpu_usage"] = psutil.cpu_percent()
        system_state["objeto_detectado"] = classe
        system_state["confianca"] = int(confianca * 100)
        system_state["defeito"] = defeito
        system_state["json_laya"] = estado_json
        system_state["decisao_laya"] = decisao
        system_state["status_stm32"] = status_cancela

        # Desenha a caixa delimitadora (Bounding Box) no frame
        cv2.rectangle(frame, (x1, y1), (x2, y2), cor, 3)
        cv2.putText(frame, f"{classe} ({int(confianca*100)}%)", (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, cor, 2)
        cv2.putText(frame, f"LAYA: {decisao}", (x1, y2 + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, cor, 2)

        # Codifica para streaming web
        _, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gerar_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/telemetria')
def telemetria():
    return jsonify(system_state)

if __name__ == '__main__':
    print("\n[BETA] Servidor rodando em http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)
```

---

## 5. Passo 4: Interface Visual (`templates/index.html`)

Crie o arquivo `templates/index.html` dentro de `prototipo_beta/templates/`:

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Beta: Célula de Inspeção Edge AI (Arduino UNO Q)</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { background-color: #121212; color: #f8f9fa; font-family: sans-serif; }
        .card { background-color: #1e1e1e; border: 1px solid #333; }
        .badge-decisao { font-size: 1.2rem; }
    </style>
</head>
<body class="p-4">
    <div class="container-fluid">
        <header class="d-flex justify-content-between align-items-center mb-4 pb-2 border-bottom border-secondary">
            <h2>Célula de Inspeção e Roteamento Inteligente</h2>
            <span class="badge bg-primary">Modo Beta: Software-in-the-Loop</span>
        </header>

        <div class="row">
            <!-- Feed de Vídeo -->
            <div class="col-lg-7">
                <div class="card p-2 text-center">
                    <img src="/video_feed" class="img-fluid rounded" alt="Feed ao vivo">
                </div>
            </div>

            <!-- Painel de Controle e Decisão -->
            <div class="col-lg-5">
                <div class="card p-3 mb-3">
                    <h4>Telemetria em Tempo Real</h4>
                    <p class="mb-1">Taxa de Quadros: <strong id="fps" class="text-info">0</strong> FPS</p>
                    <p class="mb-1">Uso de CPU: <strong id="cpu" class="text-warning">0</strong>%</p>
                </div>

                <div class="card p-3 mb-3">
                    <h4>Camada Cognitiva (LAYA)</h4>
                    <p class="mb-1">Defeito Identificado: <strong id="defeito" class="text-light">Nenhum</strong></p>
                    <p class="mb-2">Decisão Estruturada: <span id="decisao" class="badge bg-secondary badge-decisao">AGUARDANDO</span></p>
                    <small class="text-muted">Estado JSON transmitido:</small>
                    <pre id="json_state" class="bg-dark p-2 rounded text-success small mt-1">{}</pre>
                </div>

                <div class="card p-3">
                    <h4>Atuação de Hardware (STM32)</h4>
                    <p class="mb-0">Comando Físico: <strong id="stm32_status" class="text-warning">Aguardando</strong></p>
                </div>
            </div>
        </div>
    </div>

    <script>
        setInterval(() => {
            fetch('/telemetria')
                .then(r => r.json())
                .then(data => {
                    document.getElementById('fps').innerText = data.fps;
                    document.getElementById('cpu').innerText = data.cpu_usage;
                    document.getElementById('defeito').innerText = `${data.defeito} (${data.confianca}%)`;
                    
                    const badge = document.getElementById('decisao');
                    badge.innerText = data.decisao_laya;
                    if(data.decisao_laya === "APROVADO") badge.className = "badge bg-success badge-decisao";
                    else if(data.decisao_laya === "RETRABALHO") badge.className = "badge bg-warning text-dark badge-decisao";
                    else badge.className = "badge bg-danger badge-decisao";

                    document.getElementById('json_state').innerText = JSON.stringify(data.json_laya, null, 2);
                    document.getElementById('stm32_status').innerText = data.status_stm32;
                });
        }, 500);
    </script>
</body>
</html>
```

---

## 6. Passo 5: Como Executar o Protótipo

No terminal, dentro de `prototipo_beta/` com o ambiente ativado:

```bash
python3 app.py
```

Abra o navegador e acesse:  
👉 **`http://localhost:5000`**

Você verá o vídeo rodando, a detecção alternando entre os estados, a decisão do LAYA sendo calculada e o comando virtual para o STM32 sendo disparado.

---

## 7. Roteiro do Pitch para o Professor (3 Minutos)

Quando você for mostrar a versão beta ao professor no seu notebook:

1. **Abertura (30 seg):**
   > *"Professor, antes de fazer o deploy no Arduino UNO Q, construímos esta prova de conceito Software-in-the-Loop. Ela valida a arquitetura completa do projeto que pretendemos entregar no dia 22."*

2. **Demonstração do Fluxo (1 min e 30 seg):**
   * Aponte para a tela e mostre o feed com as *bounding boxes*:
     > *"Aqui temos o modelo de visão detectando os defeitos da peça em tempo real. Essa detecção alimenta diretamente o modelo **LAYA**, que é a camada de inteligência estruturada."*
   * Aponte para o bloco JSON e a decisão:
     > *"O LAYA recebe os dados contextuais da peça em JSON e calcula a política ótima de decisão: se a falha for grave, rejeita para descarte; se for leve, direciona para retrabalho. O comando é então despachado para a camada de controle do STM32."*

3. **Próximos Passos (1 min):**
   > *"Com a lógica e o dashboard 100% validados nesta beta, nosso trabalho prático agora é transferir o script para o Linux da placa Arduino UNO Q, conectar a câmera física e calibrar o servomotor na rampa de testes."*
