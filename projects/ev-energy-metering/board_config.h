#ifndef BOARD_CONFIG_H
#define BOARD_CONFIG_H

#include "at32f421.h"

/* --- Firmware Metadata --- */
#define FW_VERSION_MAJOR        1
#define FW_VERSION_MINOR        0
#define FW_VERSION_PATCH        0

/* --- Relay Outputs (Active High) --- */
#define RELAY_GPIO_PORT         GPIOB
#define RELAY_GPIO_CLK          CRM_GPIOB_PERIPH_CLOCK
#define RELAY_CH1_PIN           GPIO_PINS_1   /* PB1: Charging Output 1 */
#define RELAY_CH2_PIN           GPIO_PINS_0   /* PB0: Charging Output 2 */

/* --- ESP-01 Wi-Fi UART (USART1: PA9 TX, PA10 RX) --- */
#define ESP_USART               USART1
#define ESP_USART_CLK           CRM_USART1_PERIPH_CLOCK
#define ESP_USART_IRQn          USART1_IRQn
#define ESP_GPIO_PORT           GPIOA
#define ESP_GPIO_CLK            CRM_GPIOA_PERIPH_CLOCK
#define ESP_TX_PIN              GPIO_PINS_9
#define ESP_RX_PIN              GPIO_PINS_10
#define ESP_TX_PIN_SRC          GPIO_PINS_SOURCE9
#define ESP_RX_PIN_SRC          GPIO_PINS_SOURCE10
#define ESP_BAUDRATE            115200

/* --- BL0939 Energy Metering UART (USART2: PA2 TX, PA3 RX) --- */
#define BL0939_USART            USART2
#define BL0939_USART_CLK        CRM_USART2_PERIPH_CLOCK
#define BL0939_GPIO_PORT        GPIOA
#define BL0939_GPIO_CLK         CRM_GPIOA_PERIPH_CLOCK
#define BL0939_TX_PIN           GPIO_PINS_2
#define BL0939_RX_PIN           GPIO_PINS_3
#define BL0939_TX_PIN_SRC       GPIO_PINS_SOURCE2
#define BL0939_RX_PIN_SRC       GPIO_PINS_SOURCE3
#define BL0939_BAUDRATE         4800
#define BL0939_READ_HDR         0x55          /* Hardware Address 5 */
#define BL0939_WRITE_HDR        0xA5

/* --- Default Wi-Fi Credentials (Move to NVM/SoftAP in next phase) --- */
#define DEFAULT_WIFI_SSID       "YOUR_WIFI_SSID"  /* redacted for portfolio */
#define DEFAULT_WIFI_PASS       "YOUR_WIFI_PASSWORD"  /* redacted for portfolio */

#endif /* BOARD_CONFIG_H */
