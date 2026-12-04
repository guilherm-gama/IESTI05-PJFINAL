#include "Arduino_RouterBridge.h"

extern "C" void matrixBegin();
extern "C" void matrixWrite(const uint32_t* buf);

// Physical contact / standing-water level sensor on D13 (adjacent to GND on UNO Q header!)
// Open (HIGH via INPUT_PULLUP) -> DRY (standing_water = 0)
// Closed to GND (via resistor/switch between D13 and GND) -> WET (standing_water = 1)
const int PIN_WATER_SENSOR = 13;

// LSB-first 8x13 LED Matrix icons
const uint32_t FRAME_OK[4]    = { 0x84A4291E, 0x5211908C, 0x04479242, 0x00000000 }; // OK
const uint32_t FRAME_MED[4]   = { 0x60630000, 0x4040000C, 0x007C0410, 0x00000000 }; // Mid
const uint32_t FRAME_ALERT[4] = { 0x801C00E0, 0x04007003, 0x00380000, 0x00000007 }; // Big !

bool waterDetected = false;

void setRGB(bool r, bool g, bool b) {
    // Active LOW on Arduino UNO Q built-in RGB LEDs (LED3 & LED4)
    digitalWrite(LED3_R, r ? LOW : HIGH);
    digitalWrite(LED3_G, g ? LOW : HIGH);
    digitalWrite(LED3_B, b ? LOW : HIGH);
    digitalWrite(LED4_R, r ? LOW : HIGH);
    digitalWrite(LED4_G, g ? LOW : HIGH);
    digitalWrite(LED4_B, b ? LOW : HIGH);
}

String get_sensor_data() {
    waterDetected = (digitalRead(PIN_WATER_SENSOR) == LOW);
    return waterDetected ? "1" : "0";
}

void set_risk_led(String level) {
    if (level == "high") {
        setRGB(true, false, false);  // RED
        matrixWrite(FRAME_ALERT);    // !
    } else if (level == "medium") {
        setRGB(true, true, false);   // YELLOW
        matrixWrite(FRAME_MED);
    } else {
        setRGB(false, true, false);  // GREEN
        matrixWrite(FRAME_OK);       // OK
    }
}

void setup() {
    pinMode(PIN_WATER_SENSOR, INPUT_PULLUP);
    pinMode(LED3_R, OUTPUT); pinMode(LED3_G, OUTPUT); pinMode(LED3_B, OUTPUT);
    pinMode(LED4_R, OUTPUT); pinMode(LED4_G, OUTPUT); pinMode(LED4_B, OUTPUT);

    matrixBegin();
    setRGB(false, true, false);
    matrixWrite(FRAME_OK);

    Bridge.begin();
    Bridge.provide("get_sensor_data", get_sensor_data);
    Bridge.provide("set_risk_led", set_risk_led);
}

void loop() {
    delay(50);
}
