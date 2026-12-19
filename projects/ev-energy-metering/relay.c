#include "relay.h"
#include "board_config.h"
#include "app_config.h"
#include "bsp_clock.h"

static bool     g_relay_state[RELAY_COUNT] = {false, false};
static uint32_t g_last_switch_ms[RELAY_COUNT] = {0, 0};

void relay_init(void) {
    gpio_init_type gpio_init_struct;
    crm_periph_clock_enable(RELAY_GPIO_CLK, TRUE);

    gpio_default_para_init(&gpio_init_struct);
    gpio_init_struct.gpio_drive_strength = GPIO_DRIVE_STRENGTH_STRONGER;
    gpio_init_struct.gpio_out_type       = GPIO_OUTPUT_PUSH_PULL;
    gpio_init_struct.gpio_mode           = GPIO_MODE_OUTPUT;
    gpio_init_struct.gpio_pull           = GPIO_PULL_NONE;
    gpio_init_struct.gpio_pins           = RELAY_CH1_PIN | RELAY_CH2_PIN;
    gpio_init(RELAY_GPIO_PORT, &gpio_init_struct);

    relay_all_off();
}

bool relay_set(relay_channel_t ch, bool on) {
    if (ch >= RELAY_COUNT) {
        return false;
    }

    uint32_t now = bsp_millis();
    /* Always allow immediate turn-OFF for safety; rate-limit turn-ON */
    if (on && (now - g_last_switch_ms[ch] < RELAY_MIN_SWITCH_INTERVAL_MS)) {
        return false;
    }

    uint16_t pin = (ch == RELAY_CH1) ? RELAY_CH1_PIN : RELAY_CH2_PIN;
    if (on) {
        gpio_bits_set(RELAY_GPIO_PORT, pin);
    } else {
        gpio_bits_reset(RELAY_GPIO_PORT, pin);
    }

    g_relay_state[ch] = on;
    g_last_switch_ms[ch] = now;
    return true;
}

bool relay_get(relay_channel_t ch) {
    if (ch >= RELAY_COUNT) {
        return false;
    }
    return g_relay_state[ch];
}

void relay_all_off(void) {
    gpio_bits_reset(RELAY_GPIO_PORT, RELAY_CH1_PIN | RELAY_CH2_PIN);
    g_relay_state[RELAY_CH1] = false;
    g_relay_state[RELAY_CH2] = false;
}
