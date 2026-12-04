#include "Arduino_RouterBridge.h"

extern "C" void matrixBegin();
extern "C" void matrixWrite(const uint32_t* buf);

// Exact LSB-first 8x13 LED Matrix frames (104 bits)
const uint32_t FRAME_OFF[4]   = { 0x00000000, 0x00000000, 0x00000000, 0x00000000 };
const uint32_t FRAME_ALERT[4] = { 0x801C00E0, 0x04007003, 0x00380000, 0x00000007 }; // Big !
const uint32_t FRAME_OK[4]    = { 0x84A4291E, 0x5211908C, 0x04479242, 0x00000000 }; // Letters OK
const uint32_t FRAME_HEART[4] = { 0xF9F7C71C, 0x3F83FE3F, 0x003803E0, 0x00000002 }; // Heart
const uint32_t FRAME_SMILE[4] = { 0x60630000, 0x4040000C, 0x007C0410, 0x00000000 }; // Smile

void set_led(bool state) {
    digitalWrite(LED_BUILTIN, state ? LOW : HIGH);
}

void set_matrix(String pattern) {
    if (pattern == "alert") {
        matrixWrite(FRAME_ALERT);
    } else if (pattern == "ok") {
        matrixWrite(FRAME_OK);
    } else if (pattern == "heart") {
        matrixWrite(FRAME_HEART);
    } else if (pattern == "smile") {
        matrixWrite(FRAME_SMILE);
    } else {
        matrixWrite(FRAME_OFF);
    }
}

void setup() {
    pinMode(LED_BUILTIN, OUTPUT);
    digitalWrite(LED_BUILTIN, HIGH);
    matrixBegin();
    matrixWrite(FRAME_OFF);

    Bridge.begin();
    Bridge.provide("set_led", set_led);
    Bridge.provide("set_matrix", set_matrix);
}

void loop() {
}
