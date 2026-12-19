#ifndef ESP_AT_H
#define ESP_AT_H

#include <stdint.h>
#include <stdbool.h>

typedef enum {
    ESP_RESP_NONE = 0,
    ESP_RESP_OK,
    ESP_RESP_ERROR,
    ESP_RESP_FAIL,
    ESP_RESP_WIFI_GOT_IP,
    ESP_RESP_WIFI_DISCONNECT
} esp_resp_t;

typedef struct {
    bool       wifi_connected;
    char       ip_addr[20];
    char       last_line[64];
    uint32_t   rx_bytes_total;
    esp_resp_t last_event;
} esp_status_t;

void esp_at_init(void);
void esp_at_send_cmd(const char *cmd);
void esp_at_process(void);
void esp_at_clear_event(void);
const esp_status_t *esp_at_get_status(void);

#endif /* ESP_AT_H */
