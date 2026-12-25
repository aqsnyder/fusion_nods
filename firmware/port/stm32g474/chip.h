/* Made by chip.py from ST's header stm32g474xx.h: only what is used. The names are those of the reference manual RM0440 */
#ifndef CHIP_H
#define CHIP_H

#include <stdint.h>

typedef struct {
    volatile uint32_t CSR;
    uint32_t gap_4[1];
    volatile uint32_t CCR;
} ADC_Common_TypeDef;

typedef struct {
    volatile uint32_t ISR;
    uint32_t gap_4[1];
    volatile uint32_t CR;
    volatile uint32_t CFGR;
    uint32_t gap_10[1];
    volatile uint32_t SMPR1;
    volatile uint32_t SMPR2;
    uint32_t gap_1c[5];
    volatile uint32_t SQR1;
    uint32_t gap_34[3];
    volatile uint32_t DR;
} ADC_TypeDef;

typedef struct {
    uint32_t gap_0[1];
    volatile uint32_t CR;
    volatile uint32_t APB1FZR1;
} DBGMCU_TypeDef;

typedef struct {
    volatile uint32_t CCR;
} DMAMUX_Channel_TypeDef;

typedef struct {
    volatile uint32_t CCR;
    volatile uint32_t CNDTR;
    volatile uint32_t CPAR;
    volatile uint32_t CMAR;
} DMA_Channel_TypeDef;

typedef struct {
    volatile uint32_t IMR1;
    uint32_t gap_4[1];
    volatile uint32_t RTSR1;
    volatile uint32_t FTSR1;
    uint32_t gap_10[1];
    volatile uint32_t PR1;
} EXTI_TypeDef;

typedef struct {
    volatile uint32_t ACR;
    uint32_t gap_4[1];
    volatile uint32_t KEYR;
    volatile uint32_t OPTKEYR;
    volatile uint32_t SR;
    volatile uint32_t CR;
    volatile uint32_t ECCR;
    uint32_t gap_1c[1];
    volatile uint32_t OPTR;
} FLASH_TypeDef;

typedef struct {
    volatile uint32_t MODER;
    volatile uint32_t OTYPER;
    volatile uint32_t OSPEEDR;
    volatile uint32_t PUPDR;
    volatile uint32_t IDR;
    uint32_t gap_14[1];
    volatile uint32_t BSRR;
    uint32_t gap_1c[1];
    volatile uint32_t AFR[2];
    volatile uint32_t BRR;
} GPIO_TypeDef;

typedef struct {
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    uint32_t gap_8[2];
    volatile uint32_t TIMINGR;
    uint32_t gap_14[1];
    volatile uint32_t ISR;
    volatile uint32_t ICR;
    uint32_t gap_20[1];
    volatile uint32_t RXDR;
    volatile uint32_t TXDR;
} I2C_TypeDef;

typedef struct {
    volatile uint32_t KR;
    volatile uint32_t PR;
    volatile uint32_t RLR;
    volatile uint32_t SR;
} IWDG_TypeDef;

typedef struct {
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    volatile uint32_t CR3;
    uint32_t gap_c[29];
    volatile uint32_t CR5;
} PWR_TypeDef;

typedef struct {
    volatile uint32_t CR;
    uint32_t gap_4[1];
    volatile uint32_t CFGR;
    volatile uint32_t PLLCFGR;
    uint32_t gap_10[14];
    volatile uint32_t AHB1ENR;
    volatile uint32_t AHB2ENR;
    uint32_t gap_50[2];
    volatile uint32_t APB1ENR1;
    volatile uint32_t APB1ENR2;
    volatile uint32_t APB2ENR;
    uint32_t gap_64[11];
    volatile uint32_t BDCR;
    volatile uint32_t CSR;
    uint32_t gap_98[1];
    volatile uint32_t CCIPR2;
} RCC_TypeDef;

typedef struct {
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    volatile uint32_t SR;
    volatile uint32_t DR;
} SPI_TypeDef;

typedef struct {
    uint32_t gap_0[2];
    volatile uint32_t EXTICR[4];
} SYSCFG_TypeDef;

typedef struct {
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    uint32_t gap_8[1];
    volatile uint32_t DIER;
    volatile uint32_t SR;
    volatile uint32_t EGR;
    uint32_t gap_18[1];
    volatile uint32_t CCMR2;
    volatile uint32_t CCER;
    volatile uint32_t CNT;
    volatile uint32_t PSC;
    volatile uint32_t ARR;
    uint32_t gap_30[1];
    volatile uint32_t CCR1;
    uint32_t gap_38[1];
    volatile uint32_t CCR3;
    volatile uint32_t CCR4;
} TIM_TypeDef;

typedef struct {
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    volatile uint32_t CR3;
    volatile uint32_t BRR;
    uint32_t gap_10[3];
    volatile uint32_t ISR;
    volatile uint32_t ICR;
    volatile uint32_t RDR;
    volatile uint32_t TDR;
} USART_TypeDef;

#define ADC1_BASE 0x50000000u
#define ADC1 ((ADC_TypeDef *)ADC1_BASE)
#define ADC12_COMMON_BASE 0x50000300u
#define ADC12_COMMON ((ADC_Common_TypeDef *)ADC12_COMMON_BASE)
#define ADC2_BASE 0x50000100u
#define ADC2 ((ADC_TypeDef *)ADC2_BASE)
#define DBGMCU_BASE 0xe0042000u
#define DBGMCU ((DBGMCU_TypeDef *)DBGMCU_BASE)
#define DMA1_Channel1_BASE 0x40020008u
#define DMA1_Channel1 ((DMA_Channel_TypeDef *)DMA1_Channel1_BASE)
#define DMA1_Channel2_BASE 0x4002001cu
#define DMA1_Channel2 ((DMA_Channel_TypeDef *)DMA1_Channel2_BASE)
#define DMAMUX1_Channel0_BASE 0x40020800u
#define DMAMUX1_Channel0 ((DMAMUX_Channel_TypeDef *)DMAMUX1_Channel0_BASE)
#define DMAMUX1_Channel1_BASE 0x40020804u
#define DMAMUX1_Channel1 ((DMAMUX_Channel_TypeDef *)DMAMUX1_Channel1_BASE)
#define EXTI_BASE 0x40010400u
#define EXTI ((EXTI_TypeDef *)EXTI_BASE)
#define FLASH_BASE 0x40022000u
#define FLASH ((FLASH_TypeDef *)FLASH_BASE)
#define GPIOA_BASE 0x48000000u
#define GPIOA ((GPIO_TypeDef *)GPIOA_BASE)
#define GPIOB_BASE 0x48000400u
#define GPIOB ((GPIO_TypeDef *)GPIOB_BASE)
#define GPIOC_BASE 0x48000800u
#define GPIOC ((GPIO_TypeDef *)GPIOC_BASE)
#define GPIOF_BASE 0x48001400u
#define GPIOF ((GPIO_TypeDef *)GPIOF_BASE)
#define I2C4_BASE 0x40008400u
#define I2C4 ((I2C_TypeDef *)I2C4_BASE)
#define IWDG_BASE 0x40003000u
#define IWDG ((IWDG_TypeDef *)IWDG_BASE)
#define PWR_BASE 0x40007000u
#define PWR ((PWR_TypeDef *)PWR_BASE)
#define RCC_BASE 0x40021000u
#define RCC ((RCC_TypeDef *)RCC_BASE)
#define SPI1_BASE 0x40013000u
#define SPI1 ((SPI_TypeDef *)SPI1_BASE)
#define SPI2_BASE 0x40003800u
#define SPI2 ((SPI_TypeDef *)SPI2_BASE)
#define SYSCFG_BASE 0x40010000u
#define SYSCFG ((SYSCFG_TypeDef *)SYSCFG_BASE)
#define TIM2_BASE 0x40000000u
#define TIM2 ((TIM_TypeDef *)TIM2_BASE)
#define TIM3_BASE 0x40000400u
#define TIM3 ((TIM_TypeDef *)TIM3_BASE)
#define USART1_BASE 0x40013800u
#define USART1 ((USART_TypeDef *)USART1_BASE)

#define ADC_CCR_CKMODE_Pos 16
#define ADC_CR_ADCAL 0x80000000u
#define ADC_CR_ADDIS 0x00000002u
#define ADC_CR_ADEN 0x00000001u
#define ADC_CR_ADSTART 0x00000004u
#define ADC_CR_ADVREGEN 0x10000000u
#define ADC_CR_DEEPPWD 0x20000000u
#define ADC_ISR_ADRDY 0x00000001u
#define ADC_ISR_EOC 0x00000004u
#define ADC_SMPR1_SMP1_Pos 3
#define ADC_SMPR1_SMP2_Pos 6
#define ADC_SMPR1_SMP3_Pos 9
#define ADC_SMPR1_SMP4_Pos 12
#define ADC_SMPR2_SMP10_Pos 0
#define ADC_SQR1_SQ1_Pos 6
#define DBGMCU_APB1FZR1_DBG_IWDG_STOP 0x00001000u
#define DBGMCU_APB1FZR1_DBG_TIM2_STOP 0x00000001u
#define DBGMCU_CR_DBG_SLEEP 0x00000001u
#define DBGMCU_CR_DBG_STOP 0x00000002u
#define DMA_CCR_CIRC 0x00000020u
#define DMA_CCR_DIR 0x00000010u
#define DMA_CCR_EN 0x00000001u
#define DMA_CCR_MINC 0x00000080u
#define EXTI15_10_IRQn 40
#define FLASH_ACR_DCEN 0x00000400u
#define FLASH_ACR_DCRST 0x00001000u
#define FLASH_ACR_LATENCY 0x0000000fu
#define FLASH_ACR_LATENCY_Pos 0
#define FLASH_ACR_PRFTEN 0x00000100u
#define FLASH_CR_BKER 0x00000800u
#define FLASH_CR_LOCK 0x80000000u
#define FLASH_CR_OBL_LAUNCH 0x08000000u
#define FLASH_CR_OPTSTRT 0x00020000u
#define FLASH_CR_PER 0x00000002u
#define FLASH_CR_PG 0x00000001u
#define FLASH_CR_PNB_Pos 3
#define FLASH_CR_STRT 0x00010000u
#define FLASH_ECCR_ECCD 0x80000000u
#define FLASH_OPTR_IWDG_STOP 0x00020000u
#define FLASH_SR_BSY 0x00010000u
#define I2C_CR1_PE 0x00000001u
#define I2C_CR2_AUTOEND 0x02000000u
#define I2C_CR2_NBYTES_Pos 16
#define I2C_CR2_RD_WRN 0x00000400u
#define I2C_CR2_START 0x00002000u
#define I2C_ICR_NACKCF 0x00000010u
#define I2C_ICR_STOPCF 0x00000020u
#define I2C_ISR_NACKF 0x00000010u
#define I2C_ISR_RXNE 0x00000004u
#define I2C_ISR_STOPF 0x00000020u
#define I2C_ISR_TC 0x00000040u
#define I2C_ISR_TXE 0x00000001u
#define I2C_ISR_TXIS 0x00000002u
#define PWR_CR1_DBP 0x00000100u
#define PWR_CR1_LPMS 0x00000007u
#define PWR_CR1_LPMS_STOP1 0x00000001u
#define PWR_CR3_UCPD_DBDIS 0x00004000u
#define PWR_CR5_R1MODE 0x00000100u
#define RCC_AHB1ENR_DMA1EN 0x00000001u
#define RCC_AHB1ENR_DMAMUX1EN 0x00000004u
#define RCC_AHB2ENR_ADC12EN 0x00002000u
#define RCC_AHB2ENR_GPIOAEN 0x00000001u
#define RCC_AHB2ENR_GPIOBEN 0x00000002u
#define RCC_AHB2ENR_GPIOCEN 0x00000004u
#define RCC_AHB2ENR_GPIOFEN 0x00000020u
#define RCC_APB1ENR1_PWREN 0x10000000u
#define RCC_APB1ENR1_SPI2EN 0x00004000u
#define RCC_APB1ENR1_TIM2EN 0x00000001u
#define RCC_APB1ENR1_TIM3EN 0x00000002u
#define RCC_APB1ENR2_I2C4EN 0x00000002u
#define RCC_APB2ENR_SPI1EN 0x00001000u
#define RCC_APB2ENR_SYSCFGEN 0x00000001u
#define RCC_APB2ENR_USART1EN 0x00004000u
#define RCC_BDCR_BDRST 0x00010000u
#define RCC_BDCR_LSCOEN 0x01000000u
#define RCC_BDCR_LSEON 0x00000001u
#define RCC_CCIPR2_I2C4SEL_1 0x00000002u
#define RCC_CFGR_HPRE_DIV2 0x00000080u
#define RCC_CFGR_SWS 0x0000000cu
#define RCC_CFGR_SWS_PLL 0x0000000cu
#define RCC_CFGR_SW_PLL 0x00000003u
#define RCC_CR_PLLON 0x01000000u
#define RCC_CR_PLLRDY 0x02000000u
#define RCC_CSR_BORRSTF 0x08000000u
#define RCC_CSR_IWDGRSTF 0x20000000u
#define RCC_CSR_LSION 0x00000001u
#define RCC_CSR_OBLRSTF 0x02000000u
#define RCC_CSR_PINRSTF 0x04000000u
#define RCC_CSR_RMVF 0x00800000u
#define RCC_CSR_SFTRSTF 0x10000000u
#define RCC_PLLCFGR_PLLM_Pos 4
#define RCC_PLLCFGR_PLLN_Pos 8
#define RCC_PLLCFGR_PLLREN 0x01000000u
#define RCC_PLLCFGR_PLLSRC_HSI 0x00000002u
#define SPI_CR1_BR_Pos 3
#define SPI_CR1_MSTR 0x00000004u
#define SPI_CR1_SPE 0x00000040u
#define SPI_CR1_SSI 0x00000100u
#define SPI_CR1_SSM 0x00000200u
#define SPI_CR2_DS_Pos 8
#define SPI_CR2_FRXTH 0x00001000u
#define SPI_SR_BSY 0x00000080u
#define SPI_SR_RXNE 0x00000001u
#define SYSCFG_EXTICR3_EXTI11_Pos 12
#define SYSCFG_EXTICR4_EXTI13_Pos 4
#define SYSCFG_EXTICR4_EXTI14_Pos 8
#define SYSCFG_EXTICR4_EXTI15_Pos 12
#define TIM2_IRQn 28
#define TIM_CCER_CC3E 0x00000100u
#define TIM_CCER_CC4E 0x00001000u
#define TIM_CCMR2_CC3S_0 0x00000001u
#define TIM_CCMR2_CC4S_0 0x00000100u
#define TIM_CCMR2_OC3M_Pos 4
#define TIM_CCMR2_OC3PE 0x00000008u
#define TIM_CCMR2_OC4M_Pos 12
#define TIM_CCMR2_OC4PE 0x00000800u
#define TIM_CR1_CEN 0x00000001u
#define TIM_DIER_CC1IE 0x00000002u
#define TIM_DIER_CC3IE 0x00000008u
#define TIM_DIER_CC4IE 0x00000010u
#define TIM_EGR_UG 0x00000001u
#define TIM_SR_CC1IF 0x00000002u
#define TIM_SR_CC3IF 0x00000008u
#define TIM_SR_CC4IF 0x00000010u
#define USART_CR1_RE 0x00000004u
#define USART_CR1_TE 0x00000008u
#define USART_CR1_UE 0x00000001u
#define USART_CR3_DMAR 0x00000040u
#define USART_CR3_DMAT 0x00000080u
#define USART_CR3_OVRDIS 0x00001000u

#endif
