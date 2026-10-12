import cv2
import time
import json
import psutil
import numpy as np
import os
import threading
from flask import Flask, render_template, Response, jsonify

# Importação oficial do LAYA
try:
    import laya
    print("\n[LAYA] Carregando pesos oficiais do modelo (convaiinnovations/laya)...")
    laya_agent = laya.load("convaiinnovations/laya")
    REAL_LAYA_ACTIVE = True
    print("[LAYA] Modelo LAYA oficial carregado com sucesso!\n")
except Exception as e:
    print(f"\n[AVISO] Falha ao carregar modelo LAYA real: {e}. Usando modo de contingência.\n")
    laya_agent = None
    REAL_LAYA_ACTIVE = False

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True

VIDEO_SOURCE = "video_teste.mp4"

# Estado compartilhado da aplicação
system_state = {
    "fps": 0.0,
    "cpu_usage": 0.0,
    "objeto_detectado": "Aguardando...",
    "confianca": 0,
    "defeito": "Nenhum",
    "json_laya": {},
    "decisao_laya": "AGUARDANDO",
    "confianca_laya": 0.0,
    "probabilidades_laya": {"APROVADO": 0.0, "RETRABALHO": 0.0, "DESCARTE": 0.0},
    "latencia_laya_ms": 0.0,
    "status_stm32": "Cancela Neutra (0°)",
    "angulo_stm32": 0,
    "pwm_us": 1000,
    "cor_stm32": "secondary",
    "modelo_real": REAL_LAYA_ACTIVE
}

# Questão estruturada enviada ao LAYA (System One Choice Primitive)
LAYA_QUESTIONS = {
    "action": {
        "type": "choice",
        "instructions": "Determine the manufacturing quality action for the inspected part based on the detected defect.",
        "criteria": {
            "APROVADO": "No defect, clean smooth surface within normal tolerances",
            "RETRABALHO": "Minor surface scratch, stain, or slight imperfection that can be repaired or cleaned",
            "DESCARTE": "Severe structural damage, puncture, crack, deep hole or critical defect"
        }
    }
}

class STM32Mock:
    """Simulação da camada de controle de tempo real do microcontrolador STM32U585"""
    def enviar_comando(self, decisao):
        if decisao == "DESCARTE":
            return {"status": "Cancela acionada para 90° [REJEIÇÃO - SUCATA]", "angulo": 90, "pwm_us": 2000, "cor": "danger"}
        elif decisao == "RETRABALHO":
            return {"status": "Cancela acionada para 45° [DESVIO - LINHA B]", "angulo": 45, "pwm_us": 1500, "cor": "warning"}
        elif decisao == "APROVADO":
            return {"status": "Cancela na posição 0° [APROVADO - EMBALAGEM]", "angulo": 0, "pwm_us": 1000, "cor": "success"}
        return {"status": "Cancela Neutra (0°)", "angulo": 0, "pwm_us": 1000, "cor": "secondary"}

stm32 = STM32Mock()

# Controle de inferência em thread separada para não travar o FPS do vídeo
laya_lock = threading.Lock()
ultimo_defeito_processado = None

def inferir_laya_async(estado_json):
    """Executa a inferência real do LAYA em segundo plano"""
    global system_state
    
    t_inicio = time.time()
    
    if REAL_LAYA_ACTIVE and laya_agent is not None:
        try:
            res = laya_agent.predict(state=estado_json, questions=LAYA_QUESTIONS)
            detalhes = res["answers"]["action"]
            decisao = detalhes.get("choice", "APROVADO")
            probs = detalhes.get("probabilities", {})
            confianca_calibrada = detalhes.get("answer_confidence", 0.0)
        except Exception as err:
            print(f"[ERRO LAYA INFERÊNCIA]: {err}")
            decisao = "APROVADO"
            probs = {}
            confianca_calibrada = 0.0
    else:
        # Fallback se o modelo não estiver carregado
        defeito = estado_json.get("defeito", "")
        if "grave" in defeito:
            decisao = "DESCARTE"
        elif "arranhão" in defeito or "superficial" in defeito:
            decisao = "RETRABALHO"
        else:
            decisao = "APROVADO"
        probs = {decisao: 0.95}
        confianca_calibrada = 0.95

    latencia_ms = round((time.time() - t_inicio) * 1000, 1)
    info_cancela = stm32.enviar_comando(decisao)

    with laya_lock:
        system_state["decisao_laya"] = decisao
        system_state["confianca_laya"] = round(confianca_calibrada * 100, 1)
        system_state["probabilidades_laya"] = {k: round(v * 100, 1) for k, v in probs.items()}
        system_state["latencia_laya_ms"] = latencia_ms
        system_state["status_stm32"] = info_cancela["status"]
        system_state["angulo_stm32"] = info_cancela["angulo"]
        system_state["pwm_us"] = info_cancela["pwm_us"]
        system_state["cor_stm32"] = info_cancela["cor"]

def disparar_decisao_laya(estado_json):
    global ultimo_defeito_processado
    defeito_atual = estado_json.get("defect") or estado_json.get("defeito")
    
    # Executa a inferência sempre que a peça ou estado de defeito mudar
    if defeito_atual != ultimo_defeito_processado and defeito_atual is not None:
        ultimo_defeito_processado = defeito_atual
        thread = threading.Thread(target=inferir_laya_async, args=(estado_json,), daemon=True)
        thread.start()

def gerar_frame_sintetico(frame_count):
    """Gera visualização de esteira caso não haja vídeo/webcam"""
    h, w = 480, 640
    frame = np.full((h, w, 3), 45, dtype=np.uint8)
    
    offset = (frame_count * 5) % 80
    for y in range(0, h, 80):
        y_pos = (y + offset) % h
        cv2.line(frame, (0, y_pos), (w, y_pos), (70, 70, 70), 2)

    pos_x = int((frame_count * 8) % (w + 100)) - 50
    pos_y = h // 2
    ciclo = (frame_count // 90) % 3

    if 50 < pos_x < w - 50:
        if ciclo == 0:
            cv2.circle(frame, (pos_x, pos_y), 45, (0, 180, 0), -1)
            cv2.circle(frame, (pos_x, pos_y), 45, (255, 255, 255), 2)
        elif ciclo == 1:
            cv2.circle(frame, (pos_x, pos_y), 45, (0, 200, 220), -1)
            cv2.circle(frame, (pos_x, pos_y), 45, (255, 255, 255), 2)
            cv2.line(frame, (pos_x - 20, pos_y - 10), (pos_x + 15, pos_y + 15), (0, 0, 255), 3)
        else:
            cv2.circle(frame, (pos_x, pos_y), 45, (0, 0, 180), -1)
            cv2.circle(frame, (pos_x, pos_y), 45, (255, 255, 255), 2)
            cv2.circle(frame, (pos_x + 10, pos_y), 15, (30, 30, 30), -1)

    return frame, ciclo, pos_x

def gerar_frames():
    global system_state
    
    cap = None
    if os.path.exists(VIDEO_SOURCE):
        cap = cv2.VideoCapture(VIDEO_SOURCE)
    else:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            cap = None

    prev_time = time.time()
    frame_count = 0

    while True:
        frame_count += 1
        curr_time = time.time()
        fps = 1.0 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0
        prev_time = curr_time

        if cap is not None and cap.isOpened():
            success, frame = cap.read()
            if not success:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            h, w, _ = frame.shape
            ciclo = (frame_count // 60) % 3
            x1, y1, x2, y2 = int(w * 0.3), int(h * 0.25), int(w * 0.7), int(h * 0.75)
        else:
            frame, ciclo, pos_x = gerar_frame_sintetico(frame_count)
            time.sleep(0.03)
            x1, y1, x2, y2 = max(0, pos_x - 55), 180, min(640, pos_x + 55), 300

        # Classificação simulada de visão computacional
        if ciclo == 0:
            classe = "peça_conforme"
            defeito = "none, clean surface within tolerances"
            confianca = 0.95
            cor = (0, 255, 0)
        elif ciclo == 1:
            classe = "defeito_superficial"
            defeito = "minor superficial scratch on the surface"
            confianca = 0.88
            cor = (0, 255, 255)
        else:
            classe = "defeito_estrutural"
            defeito = "severe structural crack and hole"
            confianca = 0.93
            cor = (0, 0, 255)

        # 1. Monta o estado estruturado em JSON para o LAYA
        estado_json = {
            "part_type": "bottle_cap",
            "visual_class": classe,
            "defect": defeito,
            "defeito": defeito,
            "detection_confidence": confianca,
            "batch_id": "BATCH-2026-X"
        }

        # 2. Dispara a decisão do LAYA real
        disparar_decisao_laya(estado_json)

        # Atualiza métricas globais
        with laya_lock:
            system_state["fps"] = round(fps, 1)
            system_state["cpu_usage"] = psutil.cpu_percent()
            system_state["objeto_detectado"] = classe
            system_state["confianca"] = int(confianca * 100)
            system_state["defeito"] = defeito
            system_state["json_laya"] = estado_json

        # Bounding Box e legendas no frame de vídeo
        decisao_atual = system_state["decisao_laya"]
        cv2.rectangle(frame, (x1, y1), (x2, y2), cor, 2)
        cv2.putText(frame, f"{classe} ({int(confianca*100)}%)", (x1, max(25, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, cor, 2)
        cv2.putText(frame, f"LAYA: {decisao_atual}", (x1, min(470, y2 + 25)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, cor, 2)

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
    with laya_lock:
        return jsonify(system_state)

if __name__ == '__main__':
    print("\n[BETA] Servidor rodando em http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)
