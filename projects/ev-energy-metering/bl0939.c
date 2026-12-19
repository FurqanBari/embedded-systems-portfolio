#include "bl0939.h"
#include "board_config.h"
#include "bsp_clock.h"

#define REG_IA_RMS      0x04
#define REG_IB_RMS      0x05
#define REG_V_RMS       0x06
#define REG_A_WATT      0x08
#define REG_B_WATT      0x09
#define REG_TPS1        0x0E

void bl0939_init(void) {
    gpio_init_type gpio_init_struct;

    crm_periph_clock_enable(BL0939_GPIO_CLK, TRUE);
    crm_periph_clock_enable(BL0939_USART_CLK, TRUE);

    /* Hardware UART interface reset pulse (>6.65ms LOW on TX) */
    gpio_default_para_init(&gpio_init_struct);
    gpio_init_struct.gpio_drive_strength = GPIO_DRIVE_STRENGTH_STRONGER;
    gpio_init_struct.gpio_out_type       = GPIO_OUTPUT_PUSH_PULL;
    gpio_init_struct.gpio_mode           = GPIO_MODE_OUTPUT;
    gpio_init_struct.gpio_pull           = GPIO_PULL_UP;
    gpio_init_struct.gpio_pins           = BL0939_TX_PIN;
    gpio_init(BL0939_GPIO_PORT, &gpio_init_struct);

    gpio_bits_reset(BL0939_GPIO_PORT, BL0939_TX_PIN);
    bsp_delay_us(10000);
    gpio_bits_set(BL0939_GPIO_PORT, BL0939_TX_PIN);
    bsp_delay_us(10000);

    gpio_init_struct.gpio_mode = GPIO_MODE_MUX;
    gpio_init_struct.gpio_pull = GPIO_PULL_UP;
    gpio_init_struct.gpio_pins = BL0939_TX_PIN | BL0939_RX_PIN;
    gpio_init(BL0939_GPIO_PORT, &gpio_init_struct);

    gpio_pin_mux_config(BL0939_GPIO_PORT, BL0939_TX_PIN_SRC, GPIO_MUX_1);
    gpio_pin_mux_config(BL0939_GPIO_PORT, BL0939_RX_PIN_SRC, GPIO_MUX_1);

    usart_init(BL0939_USART, BL0939_BAUDRATE, USART_DATA_8BITS, USART_STOP_1_BIT);
    usart_parity_selection_config(BL0939_USART, USART_PARITY_NONE);
    usart_transmitter_enable(BL0939_USART, TRUE);
    usart_receiver_enable(BL0939_USART, TRUE);
    usart_enable(BL0939_USART, TRUE);
}

bool bl0939_read_register(uint8_t reg_addr, uint32_t *out_val) {
    uint32_t timeout;
    uint8_t rx[4] = {0};
    uint8_t idx = 0;

    if (BL0939_USART->sts & 0x000FU) {
        (void)BL0939_USART->sts;
        (void)BL0939_USART->dt;
    }
    while (usart_flag_get(BL0939_USART, USART_RDBF_FLAG) != RESET) {
        (void)usart_data_receive(BL0939_USART);
    }

    timeout = 50000;
    while (usart_flag_get(BL0939_USART, USART_TDBE_FLAG) == RESET && --timeout);
    usart_data_transmit(BL0939_USART, BL0939_READ_HDR);
    timeout = 50000;
    while (usart_flag_get(BL0939_USART, USART_TDC_FLAG) == RESET && --timeout);

    bsp_delay_us(300);

    timeout = 50000;
    while (usart_flag_get(BL0939_USART, USART_TDBE_FLAG) == RESET && --timeout);
    usart_data_transmit(BL0939_USART, reg_addr);
    timeout = 50000;
    while (usart_flag_get(BL0939_USART, USART_TDC_FLAG) == RESET && --timeout);

    uint32_t start = bsp_millis();
    while ((bsp_millis() - start) < 20U && idx < 4U) {
        if (usart_flag_get(BL0939_USART, USART_RDBF_FLAG) != RESET) {
            rx[idx++] = (uint8_t)usart_data_receive(BL0939_USART);
        }
    }

    if (idx == 4U) {
        uint8_t crc = (uint8_t)(~((BL0939_READ_HDR + reg_addr + rx[0] + rx[1] + rx[2]) & 0xFFU));
        if (rx[3] == crc) {
            *out_val = ((uint32_t)rx[2] << 16) | ((uint32_t)rx[1] << 8) | (uint32_t)rx[0];
            return true;
        }
    }
    return false;
}

bool bl0939_poll_all(bl0939_data_t *data) {
    uint32_t val = 0;
    bool ok = true;

    if (bl0939_read_register(REG_V_RMS, &val)) {
        data->raw_v_rms = val;
    } else {
        ok = false;
    }
    bsp_delay_us(300);

    if (bl0939_read_register(REG_IA_RMS, &val)) {
        data->raw_ia_rms = val;
    }
    bsp_delay_us(300);

    if (bl0939_read_register(REG_IB_RMS, &val)) {
        data->raw_ib_rms = val;
    }
    bsp_delay_us(300);

    if (bl0939_read_register(REG_A_WATT, &val)) {
        data->raw_a_watt = (val & 0x800000U) ? (int32_t)(val | 0xFF000000U) : (int32_t)val;
    }
    bsp_delay_us(300);

    if (bl0939_read_register(REG_TPS1, &val)) {
        uint32_t tps = val & 0x03FFU;
        data->temp_c = ((170 * ((int32_t)(tps / 2U) - 32)) / 448) - 45;
    }

    if (ok) {
        data->valid_frames++;
        data->comm_ok = true;
    } else {
        data->error_frames++;
        data->comm_ok = false;
    }
    return ok;
}
