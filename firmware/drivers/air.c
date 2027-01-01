#include "air.h"

#include "fpga.h"

enum { DEVICE = 0x44, MEASURE = 0xfd };         /* as finely as it can */

bool air_measure(unsigned bus) {
    static const uint8_t measure = MEASURE;
    return fpga_say(bus, DEVICE, &measure, 1);
}

bool air_fetch(unsigned bus, bool damp) {
    return fpga_ask(bus, DEVICE, damp ? 6 : 3);
}

static bool share(uint32_t got, float *of) {    /* two bytes and their check, as a share of the whole range */
    uint32_t check = 0xff;
    for (int i = 16; i >= 8; i -= 8) {
        check ^= got >> i & 255;
        for (int b = 0; b < 8; b++) check = (check << 1 ^ (check & 0x80 ? 0x31 : 0)) & 255;
    }
    *of = (float)(got >> 8 & 0xffff) / 65535;
    return check == (got & 255);
}

bool air_celsius(uint32_t got, float *celsius) {
    float of;
    if (!share(got, &of)) return false;
    *celsius = 175 * of - 45;
    return true;
}

bool air_percent(uint32_t got, float *percent) {
    float of;
    if (!share(got, &of)) return false;
    *percent = 125 * of - 6;
    return true;
}
