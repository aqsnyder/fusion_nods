/* The port on board A: ST's STM32G474CEU6 at 166 MHz. Names of registers and bits are those of its reference manual RM0440,
 * https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf, and "ES" is its
 * errata sheet ES0430, https://www.st.com/resource/en/errata_sheet/es0430-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf.
 * The pins are in hw/main-board/README.md, "Microcontroller pins" */
#include "board.h"

#include <string.h>

#include "chip.h"
#include "core.h"
#include "port.h"

enum { MHZ = 166, IMU_CS = 12, FPGA_CS = 4 };
enum mode { IN, OUT, OTHER, ANALOG };
enum pull { NO, UP, DOWN };
struct pin { GPIO_TypeDef *port; uint8_t n; };

static const struct pin outs[PORT_OUTS] = {
    [PWR_EN] = {GPIOC, 4}, [POD_L_PWR] = {GPIOC, 10}, [POD_R_PWR] = {GPIOC, 11}, [CORE_EN] = {GPIOB, 6}, [CRESET_N] = {GPIOA, 8},
    [ILLUM_ARM] = {GPIOB, 2}, [USB_SEL] = {GPIOB, 9}};

static void pin(GPIO_TypeDef *g, int n, enum mode mode, int function, enum pull pull) {
    g->AFR[n / 8] = (g->AFR[n / 8] & ~(15u << n % 8 * 4)) | (uint32_t)function << n % 8 * 4;
    g->PUPDR = (g->PUPDR & ~(3u << 2 * n)) | (uint32_t)pull << 2 * n;
    g->MODER = (g->MODER & ~(3u << 2 * n)) | (uint32_t)mode << 2 * n;
}

static void level(GPIO_TypeDef *g, int n, bool high) { g->BSRR = 1u << (high ? n : n + 16); }
static bool is_high(GPIO_TypeDef *g, int n) { return g->IDR >> n & 1; }

/* ---- clocks ---- */

/* 166 MHz from the chip's own 16 MHz. In the heat those may be 2 % fast (its data sheet, table 43), and more than 170 it isn't made for.
 * After deep sleep it runs from the 16 again. RM0440, 6.1.5: over 150 MHz it needs more voltage inside, and
 * the way up has a stop at half the speed */
static void clocks(void) {
    PWR->CR5 &= ~PWR_CR5_R1MODE;
    FLASH->ACR = (FLASH->ACR & ~FLASH_ACR_LATENCY) | 4 << FLASH_ACR_LATENCY_Pos | FLASH_ACR_PRFTEN;     /* it begins with both caches on */
    while ((FLASH->ACR & FLASH_ACR_LATENCY) != 4 << FLASH_ACR_LATENCY_Pos) {}
    RCC->PLLCFGR = RCC_PLLCFGR_PLLSRC_HSI | 3 << RCC_PLLCFGR_PLLM_Pos | MHZ / 2 << RCC_PLLCFGR_PLLN_Pos | RCC_PLLCFGR_PLLREN;       /* 16 / 4 x 83 / 2 */
    RCC->CR |= RCC_CR_PLLON;
    while (!(RCC->CR & RCC_CR_PLLRDY)) {}
    RCC->CFGR = RCC_CFGR_HPRE_DIV2 | RCC_CFGR_SW_PLL;
    while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {}
    for (volatile int i = 0; i < 50; i++) {}                                    /* longer than a microsecond */
    RCC->CFGR = RCC_CFGR_SW_PLL;
}

/* TIM2 counts microseconds, and takes the time of both lines that call as they rise */
static void time_begins(void) {
    TIM2->PSC = MHZ - 1;
    TIM2->ARR = ~0u;
    TIM2->EGR = TIM_EGR_UG;
    TIM2->CCMR2 = TIM_CCMR2_CC3S_0 | TIM_CCMR2_CC4S_0;
    TIM2->CCER = TIM_CCER_CC3E | TIM_CCER_CC4E;
    TIM2->SR = 0;
    TIM2->DIER = TIM_DIER_CC3IE | TIM_DIER_CC4IE;
    TIM2->CR1 = TIM_CR1_CEN;
    irq_on(TIM2_IRQn);
}

uint32_t port_now(void) { return TIM2->CNT; }

static void wait(uint32_t us) {                 /* at least that long, also when the clock is a little fast */
    for (uint32_t from = port_now(); port_now() - from <= us + us / 16 + 1;) {}
}

void lines_call(void) {
    uint32_t called = TIM2->SR;
    if (called & TIM_SR_CC3IF) picture_calls(TIM2->CCR3);                       /* reading the time also clears the flag */
    if (called & TIM_SR_CC4IF) imu_calls(TIM2->CCR4);
    barrier();                                                                  /* ES 2.1.3 */
}

/* ---- voltages ---- */

static bool measures;

static void adc_begins(ADC_TypeDef *a) {
    a->CR = 0;                                  /* out of its deep sleep */
    a->CR = ADC_CR_ADVREGEN;
    wait(20);
    a->CR = ADC_CR_ADVREGEN | ADC_CR_ADCAL;
    while (a->CR & ADC_CR_ADCAL) {}
    wait(1);
    a->ISR = ADC_ISR_ADRDY;
    a->CR = ADC_CR_ADVREGEN | ADC_CR_ADEN;
    while (!(a->ISR & ADC_ISR_ADRDY)) {}
}

static void adc_ends(ADC_TypeDef *a) {
    a->CR = ADC_CR_ADVREGEN | ADC_CR_ADDIS;
    while (a->CR & ADC_CR_ADEN) {}
    a->CR = ADC_CR_DEEPPWD;
}

static float measure(ADC_TypeDef *a, int channel) {
    if (!measures) {
        adc_begins(ADC1);
        adc_begins(ADC2);
        measures = true;
    }
    uint32_t v = 0;
    a->SQR1 = (uint32_t)channel << ADC_SQR1_SQ1_Pos;
    for (int i = 0; i < 2; i++) {               /* the first one after a pause of a millisecond may be wrong: ES 2.7.9 */
        a->CR = ADC_CR_ADVREGEN | ADC_CR_ADSTART;
        while (!(a->ISR & ADC_ISR_EOC)) {}
        v = a->DR;
    }
    return (float)v * (RAIL / 4095);
}

float port_volts(enum port_volts what) {
    switch (what) {
    case BATTERY: return measure(ADC1, 2) * (140.2f / 40.2f);
    case LIGHT_TEMP: return measure(ADC1, 1);
    default: return BOARD == BENCH ? 0 : measure(ADC1, 4) * 2;                  /* no wire leads there on the bench */
    }
}

/* ---- pins ---- */

/* The FPGA mustn't be fed through its pins while it has no supply: until it has one, what idles high stays low */
static bool to_fpga;

static void lines_to_fpga(bool on) {
    to_fpga = on;
    level(GPIOA, FPGA_CS, on);
    pin(GPIOA, 5, on ? OTHER : OUT, 5, NO);
    pin(GPIOA, 7, on ? OTHER : OUT, 5, NO);
    pin(GPIOA, 9, on ? OTHER : OUT, 7, NO);
}

/* Efinix wants the four lines of its JTAG pulled up from outside (data sheet v3.8, table 111). On board A nothing else hangs on them, so the 25 to 55 kohm in
 * this chip do it, as long as the FPGA may work. TMS is high like that, and the FPGA's test logic rests. An analogue pin has no such resistor */
static void jtag_rests(bool on) {
    pin(GPIOA, 15, on ? IN : ANALOG, 0, on ? UP : NO);
    for (int n = 3; n < 6; n++) pin(GPIOB, n, on ? IN : ANALOG, 0, on ? UP : NO);
}

void port_set(enum port_out what, bool on) {
    if (what == PWR_EN && !on) lines_to_fpga(false);
    if (what == CRESET_N) jtag_rests(on);
    level(outs[what].port, outs[what].n, on);
}

/* SYS_PG and CDONE rise to 1.8 V, and at a supply of 3.3 V this chip needs 1.92 V for a sure high (data sheet DS12288, I/O static characteristics).
 * So they are measured. The bench has neither SYS_PG nor the multiplexer: a crystal hangs on their pins there */
bool port_get(enum port_in what) {
    switch (what) {
    case KEY_FRONT: return !is_high(GPIOC, 13);
    case KEY_REAR: return !is_high(GPIOC, 14);
    case KEY_LOWER: return !is_high(GPIOC, 15);
    case SYS_PG: return BOARD == BENCH || measure(ADC2, 10) > 0.9f;
    case CDONE: return measure(ADC1, 3) > 0.9f;
    default: return BOARD == BENCH || !is_high(GPIOF, 0);           /* the multiplexer pulls it down while it takes its second input */
    }
}

/* Board F makes 5 to 100 % of the current from 46 to 84.5 % of the time if the pulses are 3.3 V high (hw/ui-board/README.md) */
void port_level(int light, float share) {
    uint32_t on = (uint32_t)((0.46f + (share - 0.05f) * (0.845f - 0.46f) / 0.95f) * (3.3f / RAIL) * (float)(TIM3->ARR + 1));
    if (light) TIM3->CCR4 = on;
    else TIM3->CCR3 = on;
}

/* ---- the FPGA, SPI1 ---- */

void port_fpga_begin(enum port_pace pace) {
    if (!to_fpga) {
        lines_to_fpga(true);
        wait(1);
    }
    SPI1->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI | (2u + pace) << SPI_CR1_BR_Pos;             /* 20.8, 10.4 or 5.2 MHz */
    SPI1->CR1 |= SPI_CR1_SPE;
    level(GPIOA, FPGA_CS, false);
}

uint32_t port_fpga_word(uint32_t out) {
    SPI1->DR = out >> 16;
    SPI1->DR = out & 0xffff;
    while (!(SPI1->SR & SPI_SR_RXNE)) {}
    uint32_t in = SPI1->DR << 16;
    while (!(SPI1->SR & SPI_SR_RXNE)) {}
    return in | (SPI1->DR & 0xffff);
}

void port_fpga_end(void) {
    while (SPI1->SR & SPI_SR_BSY) {}
    level(GPIOA, FPGA_CS, true);
}

/* ---- the motion sensor, SPI2 at 5.2 MHz ---- */

void port_imu(const uint8_t *out, uint8_t *in, size_t n) {
    bool loop = !in_interrupt();
    if (loop) irq_off(TIM2_IRQn);
    level(GPIOB, IMU_CS, false);
    volatile uint8_t *data = (volatile uint8_t *)&SPI2->DR;
    for (size_t i = 0; i < n; i++) {
        *data = out[i];
        while (!(SPI2->SR & SPI_SR_RXNE)) {}
        in[i] = *data;
    }
    while (SPI2->SR & SPI_SR_BSY) {}
    level(GPIOB, IMU_CS, true);
    if (loop) irq_on(TIM2_IRQn);
}

/* ---- the thermal core's serial line, USART1 with DMA both ways ---- */

static uint8_t heard[256];
static size_t taken;

void port_serial_put(const uint8_t *bytes, size_t n) {
    static uint8_t said[96];
    while (DMA1_Channel2->CNDTR) {}             /* the last one is still on its way: a millisecond at most */
    if (n > sizeof said) n = sizeof said;
    memcpy(said, bytes, n);
    DMA1_Channel2->CCR = 0;
    DMA1_Channel2->CMAR = (uint32_t)said;
    DMA1_Channel2->CNDTR = n;
    DMA1_Channel2->CCR = DMA_CCR_DIR | DMA_CCR_MINC | DMA_CCR_EN;
}

int port_serial_get(void) {
    if (taken == (sizeof heard - DMA1_Channel1->CNDTR) % sizeof heard) return -1;
    int byte = heard[taken];
    taken = (taken + 1) % sizeof heard;
    return byte;
}

static void serial_begins(void) {
    DMAMUX1_Channel0->CCR = 24;                 /* what USART1 has received, */
    DMAMUX1_Channel1->CCR = 25;                 /* and what it can send: RM0440, table 91 */
    DMA1_Channel1->CPAR = (uint32_t)&USART1->RDR;
    DMA1_Channel1->CMAR = (uint32_t)heard;
    DMA1_Channel1->CNDTR = sizeof heard;
    DMA1_Channel1->CCR = DMA_CCR_MINC | DMA_CCR_CIRC | DMA_CCR_EN;
    DMA1_Channel2->CPAR = (uint32_t)&USART1->TDR;
    USART1->BRR = (MHZ * 1000000 + 921600 / 2) / 921600;
    USART1->CR3 = USART_CR3_DMAR | USART_CR3_DMAT | USART_CR3_OVRDIS;
    USART1->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;
}

/* ---- the battery's data lines, I2C4 ---- */

static struct { enum port_bus state; uint8_t device, out[8], *in; size_t n_out, sent, n_in, come; uint32_t since; } bus;
static uint32_t bus_pace = 0x30420f13;          /* 100 kHz from 16 MHz: RM0440, table of examples */

static void bus_begins(void) {
    I2C4->CR1 = 0;
    (void)I2C4->CR1;                            /* it wants to be off for three clocks */
    I2C4->TIMINGR = bus_pace;
    I2C4->CR1 = I2C_CR1_PE;
}

void port_bus_fast(void) {
    bus_pace = 0x1032050b;                      /* 1.5 us low and 0.75 us high at least: with the edges 330 to 360 kHz */
    bus_begins();
}

void port_bus(uint8_t device, const uint8_t *out, size_t n_out, uint8_t *in, size_t n_in) {
    memcpy(bus.out, out, n_out);
    bus.device = device;
    bus.in = in;
    bus.n_out = n_out;
    bus.n_in = n_in;
    bus.sent = bus.come = 0;
    bus.since = port_now();
    bus.state = BUS_BUSY;
    I2C4->CR2 = (uint32_t)device << 1 | n_out << I2C_CR2_NBYTES_Pos | I2C_CR2_START | (n_in ? 0 : I2C_CR2_AUTOEND);
}

/* Takes one step whenever it is asked. Until then the clock line is held low, which the battery puts up with for two seconds */
enum port_bus port_bus_state(void) {
    if (bus.state != BUS_BUSY) return bus.state;
    uint32_t is = I2C4->ISR;
    if (is & I2C_ISR_STOPF) {                   /* by itself after the last byte, or when nobody answered */
        bus.state = is & I2C_ISR_NACKF || bus.come < bus.n_in ? BUS_FAILED : BUS_DONE;
        I2C4->ICR = I2C_ICR_STOPCF | I2C_ICR_NACKCF;
        I2C4->ISR = I2C_ISR_TXE;
    } else if (is & I2C_ISR_RXNE) {
        uint8_t byte = (uint8_t)I2C4->RXDR;
        if (bus.come < bus.n_in) bus.in[bus.come++] = byte;
    } else if (is & I2C_ISR_TXIS && bus.sent < bus.n_out) I2C4->TXDR = bus.out[bus.sent++];
    else if (is & I2C_ISR_TC) I2C4->CR2 = (uint32_t)bus.device << 1 | bus.n_in << I2C_CR2_NBYTES_Pos | I2C_CR2_RD_WRN | I2C_CR2_AUTOEND | I2C_CR2_START;
    else if (port_now() - bus.since > 100000) { /* a line is stuck */
        bus_begins();
        bus.state = BUS_FAILED;
    }
    return bus.state;
}

/* ---- the chip's own flash ---- */

/* Two halves of 256 KB, and a program in the first goes on while the second is written: therefore the settings lie there. The loader has the first 16 KB */
enum { FLASH_AT = 0x08000000, HALF = 128 };     /* pages */
static const struct { uint32_t at, pages; } areas[PORT_AREAS] = {
    [AREA_KEEP] = {0x0807f000, PORT_KEEP_PAGES}, [AREA_PLACE_A] = {0x08004000, 60}, [AREA_PLACE_B] = {0x08022000, 60},
    [AREA_CALIBRATION_A] = {0x08040000, 63}, [AREA_CALIBRATION_B] = {0x0805f800, 63}};
extern const char program_begin[];              /* flash.ld */
static bool writes;

const uint8_t *port_area(enum port_area area, size_t *size) {
    *size = areas[area].pages * PORT_PAGE;
    return (const uint8_t *)areas[area].at;
}

int port_place(void) { return (uint32_t)program_begin > areas[AREA_PLACE_B].at; }

static void flash_opens(uint32_t for_what) {
    if (FLASH->CR & FLASH_CR_LOCK) {
        FLASH->KEYR = 0x45670123;
        FLASH->KEYR = 0xcdef89ab;
    }
    FLASH->ACR &= ~FLASH_ACR_DCEN;              /* the cache for data could go wrong meanwhile: ES 2.2.2 */
    FLASH->SR = 0xc3fb;                         /* all flags of old mistakes */
    FLASH->CR = for_what;
    writes = true;
}

void port_erase(enum port_area area, int page) {
    uint32_t n = (areas[area].at - FLASH_AT) / PORT_PAGE + (uint32_t)page;
    flash_opens(FLASH_CR_PER | (n < HALF ? 0 : FLASH_CR_BKER) | n % HALF << FLASH_CR_PNB_Pos);
    FLASH->CR |= FLASH_CR_STRT;
}

void port_write(enum port_area area, size_t at, const uint8_t eight[8]) {
    uint32_t words[2];
    volatile uint32_t *to = (volatile uint32_t *)(areas[area].at + at);
    memcpy(words, eight, 8);
    flash_opens(FLASH_CR_PG);
    to[0] = words[0];
    barrier();
    to[1] = words[1];
}

bool port_flash_busy(void) {
    if (FLASH->SR & FLASH_SR_BSY) return true;
    if (writes) {
        writes = false;
        FLASH->CR = FLASH_CR_LOCK;
        FLASH->ACR |= FLASH_ACR_DCRST;
        FLASH->ACR &= ~FLASH_ACR_DCRST;
        FLASH->ACR |= FLASH_ACR_DCEN;
    }
    return false;
}

/* Once in the chip's life: the watchdog has to stand still in deep sleep, or it would wake everything twice a second. Not again if that has
 * just been tried */
static void options(void) {
    if (!(FLASH->OPTR & FLASH_OPTR_IWDG_STOP) || RCC->CSR & RCC_CSR_OBLRSTF) return;
    FLASH->KEYR = 0x45670123;
    FLASH->KEYR = 0xcdef89ab;
    FLASH->OPTKEYR = 0x08192a3b;
    FLASH->OPTKEYR = 0x4c5d6e7f;
    FLASH->OPTR &= ~FLASH_OPTR_IWDG_STOP;
    FLASH->CR |= FLASH_CR_OPTSTRT;
    while (FLASH->SR & FLASH_SR_BSY) {}
    FLASH->CR |= FLASH_CR_OBL_LAUNCH;           /* takes them over, and restarts */
    for (;;) {}
}

/* ---- watchdog and sleep ---- */

void watchdog_begins(void) {
    IWDG->KR = 0xcccc;
    IWDG->KR = 0x5555;
    IWDG->PR = 0;                               /* 32 kHz / 4 */
    IWDG->RLR = 4000;                           /* half a second */
    while (IWDG->SR) {}
    port_alive();
}

void port_alive(void) { IWDG->KR = 0xaaaa; }

/* Only the processor stands still. The first channel of TIM2 wakes it when the time is over */
void port_rest(uint32_t (*most)(void)) {
    interrupts_off();                           /* they still wake it */
    uint32_t us = most();
    if (us > 5) {                               /* less isn't worth it, and the time could be over before it sleeps */
        TIM2->CCR1 = port_now() + us;
        TIM2->SR = ~TIM_SR_CC1IF;
        TIM2->DIER |= TIM_DIER_CC1IE;
        wait_for_interrupt();
        TIM2->DIER &= ~TIM_DIER_CC1IE;
    }
    interrupts_on();
}

enum { MOTION = 1 << 11, KEYS = 1 << 13 | 1 << 14 | 1 << 15 };                  /* lines of EXTI, named after their pins */

/* Stop 1: all clocks stand still, RAM and pins stay. TIM2 can't take the time of a call then, so the motion sensor is read here */
void port_sleep(bool (*quiet)(void)) {
    interrupts_off();                           /* they still wake it */
    EXTI->PR1 = KEYS | MOTION;
    irq_forget(EXTI15_10_IRQn);
    if (quiet()) {
        if (measures) {
            adc_ends(ADC1);
            adc_ends(ADC2);
            measures = false;
        }
        if (DHCSR & DHCSR_DEBUG) DBGMCU->CR |= DBGMCU_CR_DBG_STOP | DBGMCU_CR_DBG_SLEEP;
        PWR->CR1 = (PWR->CR1 & ~PWR_CR1_LPMS) | PWR_CR1_LPMS_STOP1;
        irq_on(EXTI15_10_IRQn);
        SCB_SCR |= SCR_SLEEPDEEP;
        wait_for_interrupt();
        SCB_SCR &= ~(uint32_t)SCR_SLEEPDEEP;
        irq_off(EXTI15_10_IRQn);
        clocks();
        if (EXTI->PR1 & MOTION) imu_calls(port_now());
    }
    interrupts_on();
    port_alive();
}

/* ---- for the bench ---- */

/* The last lines that were said, in a ring laid out as SEGGER's RTT, which OpenOCD, probe-rs and J-Link read while the program runs */
static char lines[1024];
static struct {
    char name[16];
    int32_t ups, downs;
    struct { const char *name; char *to; uint32_t size, written, read, flags; } up;
} rtt;

static void put(char c) {
    uint32_t next = (rtt.up.written + 1) % sizeof lines;
    if (next == rtt.up.read) rtt.up.read = (next + 1) % sizeof lines;           /* nobody reads: the oldest go */
    lines[rtt.up.written] = c;
    rtt.up.written = next;
}

static void put_number(uint32_t n, int digits) {
    if (n > 9 || digits > 1) put_number(n / 10, digits - 1);
    put((char)('0' + n % 10));
}

void port_say(const char *text) {
    uint32_t now = port_now();
    put_number(now / 1000000, 1);
    put('.');
    put_number(now / 1000 % 1000, 3);
    put(' ');
    while (*text) put(*text++);
    put('\r');
    put('\n');
}

static void say_begins(void) {
    rtt.ups = 1;
    rtt.up.name = "Terminal";
    rtt.up.to = lines;
    rtt.up.size = sizeof lines;
    static const char name[] = "TTR REGGES";    /* backwards, so that the program itself doesn't hold what is searched for */
    for (int i = 0; i < 10; i++) rtt.name[i] = name[9 - i];
}

/* ---- all of it ---- */

void board_start(void) {
    RCC->APB1ENR1 |= RCC_APB1ENR1_PWREN;
    (void)RCC->APB1ENR1;
    PWR->CR3 |= PWR_CR3_UCPD_DBDIS;             /* or else 5 kOhm hold CORE_EN down */
    /* What outlives a restart in this chip begins empty. After a short gap in its supply anything may stand there: a crystal at the pins of two keys, or a clock at
     * CDONE's (ES 2.2.5) */
    PWR->CR1 |= PWR_CR1_DBP;
    while (!(PWR->CR1 & PWR_CR1_DBP)) {}
    RCC->BDCR = RCC_BDCR_BDRST;
    (void)RCC->BDCR;
    RCC->BDCR = 0;
    clocks();
    RCC->CSR |= RCC_CSR_LSION;
    RCC->CCIPR2 = RCC_CCIPR2_I2C4SEL_1;         /* I2C4 from the 16 MHz */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA1EN | RCC_AHB1ENR_DMAMUX1EN;
    RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN | RCC_AHB2ENR_GPIOBEN | RCC_AHB2ENR_GPIOCEN | RCC_AHB2ENR_GPIOFEN | RCC_AHB2ENR_ADC12EN;
    RCC->APB1ENR1 |= RCC_APB1ENR1_TIM2EN | RCC_APB1ENR1_TIM3EN | RCC_APB1ENR1_SPI2EN;
    RCC->APB1ENR2 |= RCC_APB1ENR2_I2C4EN;
    RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN | RCC_APB2ENR_SPI1EN | RCC_APB2ENR_USART1EN;
    (void)RCC->APB2ENR;
    SCB_VTOR = (uint32_t)program_begin;
    DBGMCU->APB1FZR1 |= DBGMCU_APB1FZR1_DBG_IWDG_STOP | DBGMCU_APB1FZR1_DBG_TIM2_STOP;
    say_begins();
    time_begins();

    /* What isn't named here stays as it is after a reset, an analogue input */
    GPIOA->OTYPER |= 1 << 8;
    GPIOB->OTYPER |= 1 << 7;
    GPIOC->OTYPER |= 1 << 6;
    GPIOA->OSPEEDR |= 2 << 2 * 5 | 2 << 2 * 7;
    GPIOB->OSPEEDR |= 1 << 2 * 13 | 1 << 2 * 15;
    for (int i = 0; i < PORT_OUTS; i++) {
        level(outs[i].port, outs[i].n, false);
        pin(outs[i].port, outs[i].n, OUT, 0, NO);
    }
    lines_to_fpga(false);
    pin(GPIOA, FPGA_CS, OUT, 0, NO);
    pin(GPIOA, 6, OTHER, 5, DOWN);
    pin(GPIOA, 10, OTHER, 7, DOWN);
    level(GPIOB, IMU_CS, true);
    pin(GPIOB, IMU_CS, OUT, 0, NO);
    pin(GPIOB, 13, OTHER, 5, NO);
    pin(GPIOB, 14, OTHER, 5, DOWN);
    pin(GPIOB, 15, OTHER, 5, NO);
    pin(GPIOB, 10, OTHER, 1, DOWN);
    pin(GPIOB, 11, OTHER, 1, DOWN);
    pin(GPIOB, 0, OTHER, 2, NO);
    pin(GPIOB, 1, OTHER, 2, NO);
    pin(GPIOB, 7, OTHER, 3, NO);
    pin(GPIOC, 6, OTHER, 8, NO);
    for (int n = 13; n < 16; n++) pin(GPIOC, n, IN, 0, UP);
    pin(GPIOF, 0, IN, 0, NO);
    jtag_rests(false);                          /* after a reset two of them are this chip's own debug pins and pulled up */

    TIM3->ARR = 2000 - 1;                       /* 83 kHz */
    TIM3->CCMR2 = 6 << TIM_CCMR2_OC3M_Pos | 6 << TIM_CCMR2_OC4M_Pos | TIM_CCMR2_OC3PE | TIM_CCMR2_OC4PE;
    TIM3->CCER = TIM_CCER_CC3E | TIM_CCER_CC4E;
    TIM3->EGR = TIM_EGR_UG;
    TIM3->CR1 = TIM_CR1_CEN;

    ADC12_COMMON->CCR = 3 << ADC_CCR_CKMODE_Pos;                                /* 41.5 MHz */
    ADC1->SMPR1 = 6 << ADC_SMPR1_SMP1_Pos | 6 << ADC_SMPR1_SMP2_Pos | 5 << ADC_SMPR1_SMP3_Pos | 6 << ADC_SMPR1_SMP4_Pos;      /* 6 us for the voltages, */
    ADC2->SMPR2 = 5 << ADC_SMPR2_SMP10_Pos;     /* and 2 for SYS_PG and CDONE */

    SPI1->CR2 = 15 << SPI_CR2_DS_Pos;
    SPI2->CR2 = 7 << SPI_CR2_DS_Pos | SPI_CR2_FRXTH;
    SPI2->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI | 4 << SPI_CR1_BR_Pos | SPI_CR1_SPE;
    serial_begins();
    bus_begins();

    SYSCFG->EXTICR[2] = 1 << SYSCFG_EXTICR3_EXTI11_Pos;                         /* line 11 is PB11, 13 to 15 are port C's */
    SYSCFG->EXTICR[3] = 2 << SYSCFG_EXTICR4_EXTI13_Pos | 2 << SYSCFG_EXTICR4_EXTI14_Pos | 2 << SYSCFG_EXTICR4_EXTI15_Pos;
    EXTI->RTSR1 |= MOTION | KEYS;               /* those that a dive has pressed, or that were stuck, come up while it sleeps as well */
    EXTI->FTSR1 |= KEYS;
    EXTI->IMR1 |= MOTION | KEYS;

    options();
    watchdog_begins();
}
