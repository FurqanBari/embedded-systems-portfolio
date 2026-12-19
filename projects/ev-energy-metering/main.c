#include "at32f421.h"
#include "bsp_clock.h"
#include "app_sm.h"
#include <stdio.h>

int fputc(int ch, FILE *f) {
    (void)f;
    return ch;
}

int main(void) {
    /* Future Bootloader Hook:
     * When bootloader is enabled at 0x08000000, relocate vector table:
     * SCB->VTOR = 0x08002000U;
     */

    bsp_clock_init();
    app_sm_init();

    /* Hand off permanently to the application state machine */
    app_sm_run();

    return 0;
}
