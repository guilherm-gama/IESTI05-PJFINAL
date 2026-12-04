# Guia do Membro: Igor — Hardware, Protoboard & Firmware MCU (STM32 / Zephyr)

## Escopo
Responsavel pela montagem fisica da bancada no Arduino UNO Q e pelo firmware que roda no microcontrolador STM32U585 (Zephyr RTOS), expondo leitura de sensores e controle de atuadores via **Bridge RPC** para o Linux.

## Lista de Materiais (Bancada)
- 1x Arduino UNO Q + cabo USB-C + fonte 5V (3A recomendada)
- Sensor 1 (Gas/Fumaca): Modulo **MQ-2** (saida analogica)
- Sensor 2 (Proximidade/Presenca): **HC-SR04** (ultrassonico) ou **PIR** (digital 3.3V)
- Atuador 1 (Visual): 1x LED RGB ou 2x LEDs (Verde e Vermelho) + resistores 220/330 Ohm
- Atuador 2 (Sonoro): 1x Buzzer ativo 5V
- Protoboard media e jumpers macho-macho / macho-femea
- Se usar HC-SR04: 1x resistor 1k Ohm e 1x resistor 2k Ohm para divisor de tensao no pino ECHO (proteger entrada 3.3V do STM32)

## O que Reaproveitar de `refs_labs/`
Consulte a pasta `refs_labs/lab13_dual_brain/physical-ai-dengue/sketch/`:
- `sketch.ino` e `sketch.yaml`: ja implementam a comunicacao **Bridge RPC** (`Bridge.begin()`, `Bridge.provide(...)`) entre STM32 e Python.
- `refs_labs/lab12_agent/edge-agent/sketch/sketch.ino`: exemplo adicional de funcoes RPC acionando atuadores.

## Tarefas
1. **Montagem Fisica:** Conectar MQ-2, HC-SR04 (com divisor de tensao no ECHO) ou PIR, LEDs e Buzzer na protoboard ligados ao Arduino UNO Q.
2. **Firmware (`sketch/sketch.ino`):**
   - Criar funcao RPC para retornar telemetria dos dois sensores (ex.: `get_telemetry` retornando leitura analogica/ppm do MQ-2 e distancia em cm ou estado de presenca).
   - Criar funcoes RPC para os atuadores (ex.: `set_led_state(status)` para verde/vermelho/amarelo e `set_buzzer(on_off)`).
3. **Teste Isolado:** Validar na placa que os sensores respondem a estimulos reais (aproximar a mao, aplicar gas/fumaca de isqueiro sem chama ou alcool) e que LEDs/buzzer acionam sem travar o loop.
4. **Documentacao de Hardware:** Anotar a **tabela de pinagem completa** (pino fisico -> componente -> tipo de sinal) e tirar fotos nitidas da montagem para passar ao Diogo incluir no `Technical_Specifications.pdf`.

## Entregaveis
1. **Bancada Fisica Montada:** Protoboard com Arduino UNO Q, MQ-2, HC-SR04 (ou PIR), LEDs e Buzzer testados e funcionando sem risco eletrico (divisor de tensao verificado, se aplicavel).
2. **Firmware na Pasta `sketch/`:**
   - `sketch/sketch.ino` e `sketch/sketch.yaml` versionados no repositorio, compilando e rodando no STM32 com Bridge RPC ativo.
3. **Documentacao de Pinagem e Circuito:**
   - Tabela de pinagem completa (Sensor/Atuador -> Pino -> Tensao/Tipo) e lista final de componentes utilizados.
   - Fotos nitidas da montagem fisica para inclusao nos PDFs e video.
4. **Evidencia de Teste:** Registro simples (saida serial ou video curto) mostrando os dois sensores lendo variacoes reais e os dois atuadores respondendo aos comandos RPC.
