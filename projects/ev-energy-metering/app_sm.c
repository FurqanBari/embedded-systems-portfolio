#include "app_sm.h"
#include "board_config.h"
#include "app_config.h"
#include "bsp_clock.h"
#include "relay.h"
#include "bl0939.h"
#include "esp_at.h"
#include <stdio.h>
#include <string.h>

typedef enum {
    APP_STATE_BOOT_WAIT = 0,
    APP_STATE_ESP_PING,
    APP_STATE_ESP_SET_MODE,
    APP_STATE_WIFI_CONNECT,
    APP_STATE_WIFI_GET_IP,
    APP_STATE_ONLINE_IDLE,
    APP_STATE_FAULT
} app_state_t;

/* Global live telemetry visible in Keil Watch 1 */
volatile app_state_t g_app_state = APP_STATE_BOOT_WAIT;
bl0939_data_t        g_meter_data;
char                 keil_debug_log[160] = "App Booting...";

static uint32_t g_state_ts_ms  = 0;
static uint32_t g_meter_ts_ms  = 0;
static uint32_t g_log_ts_ms    = 0;
static bool     g_cmd_sent     = false;

static void transition_to(app_state_t next) {
    g_app_state = next;
    g_state_ts_ms = bsp_millis();
    g_cmd_sent = false;
    esp_at_clear_event();
}

void app_sm_init(void) {
    memset(&g_meter_data, 0, sizeof(g_meter_data));
    relay_init();
    bl0939_init();
    esp_at_init();
    transition_to(APP_STATE_BOOT_WAIT);
}

void app_sm_run(void) {
    char cmd_buf[96];

    while (1) {
        uint32_t now = bsp_millis();

        /* 1. Drain ESP-01 RX ring buffer */
        esp_at_process();
        const esp_status_t *esp = esp_at_get_status();

        /* 2. Periodic BL0939 energy sampling (every 500 ms) */
        if (now - g_meter_ts_ms >= APP_METER_POLL_INTERVAL_MS) {
            g_meter_ts_ms = now;
            bl0939_poll_all(&g_meter_data);
        }

        /* 3. Master State Machine */
        switch (g_app_state) {
            case APP_STATE_BOOT_WAIT:
                if (now - g_state_ts_ms >= APP_BOOT_WAIT_MS) {
                    transition_to(APP_STATE_ESP_PING);
                }
                break;

            case APP_STATE_ESP_PING:
                if (!g_cmd_sent) {
                    esp_at_send_cmd("AT");
                    g_cmd_sent = true;
                } else if (esp->last_event == ESP_RESP_OK) {
                    transition_to(APP_STATE_ESP_SET_MODE);
                } else if (now - g_state_ts_ms >= ESP_CMD_TIMEOUT_MS) {
                    transition_to(APP_STATE_ESP_PING); /* Retry */
                }
                break;

            case APP_STATE_ESP_SET_MODE:
                if (!g_cmd_sent) {
                    esp_at_send_cmd("AT+CWMODE=1");
                    g_cmd_sent = true;
                } else if (esp->last_event == ESP_RESP_OK) {
                    transition_to(APP_STATE_WIFI_CONNECT);
                } else if (now - g_state_ts_ms >= ESP_CMD_TIMEOUT_MS) {
                    transition_to(APP_STATE_ESP_PING);
                }
                break;

            case APP_STATE_WIFI_CONNECT:
                if (!g_cmd_sent) {
                    snprintf(cmd_buf, sizeof(cmd_buf),
                             "AT+CWJAP="%s","%s"",
                             DEFAULT_WIFI_SSID, DEFAULT_WIFI_PASS);
                    esp_at_send_cmd(cmd_buf);
                    g_cmd_sent = true;
                } else if (esp->last_event == ESP_RESP_WIFI_GOT_IP ||
                           esp->last_event == ESP_RESP_OK) {
                    transition_to(APP_STATE_WIFI_GET_IP);
                } else if (esp->last_event == ESP_RESP_FAIL ||
                           (now - g_state_ts_ms >= ESP_WIFI_JOIN_TIMEOUT_MS)) {
                    transition_to(APP_STATE_WIFI_CONNECT); /* Retry join */
                }
                break;

            case APP_STATE_WIFI_GET_IP:
                if (!g_cmd_sent) {
                    esp_at_send_cmd("AT+CIFSR");
                    g_cmd_sent = true;
                } else if (esp->last_event == ESP_RESP_OK) {
                    transition_to(APP_STATE_ONLINE_IDLE);
                } else if (now - g_state_ts_ms >= ESP_IP_QUERY_TIMEOUT_MS) {
                    transition_to(APP_STATE_WIFI_GET_IP);
                }
                break;

            case APP_STATE_ONLINE_IDLE:
                /* Auto-recover if Wi-Fi drops */
                if (!esp->wifi_connected && esp->last_event == ESP_RESP_WIFI_DISCONNECT) {
                    transition_to(APP_STATE_WIFI_CONNECT);
                }
                /* Next phase: MQTT connect/publish/subscribe hooks go here */
                break;

            case APP_STATE_FAULT:
                relay_all_off();
                break;
        }

        /* 4. Live Keil Watch 1 Status String (every 250 ms) */
        if (now - g_log_ts_ms >= APP_DEBUG_LOG_INTERVAL_MS) {
            g_log_ts_ms = now;
            snprintf(keil_debug_log, sizeof(keil_debug_log),
                     "ST:%u IP:%s V:%lu T:%ldC R:%u%u",
                     (unsigned int)g_app_state,
                     esp->ip_addr,
                     (unsigned long)g_meter_data.raw_v_rms,
                     (long)g_meter_data.temp_c,
                     relay_get(RELAY_CH1) ? 1U : 0U,
                     relay_get(RELAY_CH2) ? 1U : 0U);
        }
    }
}
