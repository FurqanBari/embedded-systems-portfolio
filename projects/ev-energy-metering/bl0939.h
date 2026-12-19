#ifndef BL0939_H
#define BL0939_H

#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t raw_v_rms;
    uint32_t raw_ia_rms;
    uint32_t raw_ib_rms;
    int32_t  raw_a_watt;
    int32_t  raw_b_watt;
    int32_t  temp_c;
    uint32_t valid_frames;
    uint32_t error_frames;
    bool     comm_ok;
} bl0939_data_t;

void bl0939_init(void);
bool bl0939_read_register(uint8_t reg_addr, uint32_t *out_val);
bool bl0939_poll_all(bl0939_data_t *data);

#endif /* BL0939_H */
