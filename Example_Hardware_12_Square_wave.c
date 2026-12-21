/*
 * square_wave.c - ATmega2560 (Arduino Mega 2560), 16 MHz
 *
 * - Square wave on PB7 (pin 13, onboard LED) via Timer1 CTC interrupt
 * - UART0 commands (9600 8N1, end with '\n' or '\r'):
 *       INC -> period + STEP_MS
 *       DEC -> period - STEP_MS
 *       GET -> report period now
 * - Reports period every 10 s (Timer3, 1 s tick)
 *
 * Build:
 *   avr-gcc -mmcu=atmega2560 -DF_CPU=16000000UL -Os -Wall -o square_wave.elf square_wave.c
 *   avr-objcopy -O ihex -R .eeprom square_wave.elf square_wave.hex
 *   avrdude -p m2560 -c wiring -P /dev/ttyACM0 -b 115200 -D -U flash:w:square_wave.hex:i
 */

#ifndef F_CPU
#define F_CPU 16000000UL
#endif

#include <avr/io.h>
#include <avr/interrupt.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>

/* ---- Config ---- */
#define BAUD            9600UL
#define UBRR_VAL        ((F_CPU / (16UL * BAUD)) - 1)

#define PERIOD_MIN_MS   10u
#define PERIOD_MAX_MS   500u      /* Timer1 /64: max half period ~262 ms */
#define PERIOD_INIT_MS  100u
#define STEP_MS         10u
#define REPORT_SEC      10u

/* Timer1 /64 -> 250 ticks/ms, half period = period_ms * 125 */
#define TICKS_PER_HALF_MS 125u

#define RX_BUF_LEN      16

/* ---- Shared state ---- */
static volatile uint16_t pending_ocr;      /* new OCR1A, applied in ISR */
static volatile uint8_t  ocr_update;
static volatile uint8_t  seconds;
static volatile uint8_t  report_flag;

static volatile char     rx_line[RX_BUF_LEN];
static volatile uint8_t  rx_idx;
static volatile uint8_t  line_ready;

static uint16_t period_ms = PERIOD_INIT_MS;

/* ---- UART0 ---- */
static void uart_init(void)
{
    UBRR0H = (uint8_t)(UBRR_VAL >> 8);
    UBRR0L = (uint8_t)UBRR_VAL;
    UCSR0B = (1 << RXEN0) | (1 << TXEN0) | (1 << RXCIE0);   /* RX interrupt on */
    UCSR0C = (1 << UCSZ01) | (1 << UCSZ00);                 /* 8N1 */
}

static void uart_putc(char c)
{
    while (!(UCSR0A & (1 << UDRE0)))
        ;
    UDR0 = c;
}

static void uart_puts(const char *s)
{
    while (*s)
        uart_putc(*s++);
}

ISR(USART0_RX_vect)
{
    char c = UDR0;

    if (line_ready)                 /* previous line not handled yet */
        return;

    if (c == '\n' || c == '\r') {
        if (rx_idx > 0) {
            rx_line[rx_idx] = '\0';
            line_ready = 1;
        }
        rx_idx = 0;
    } else if (rx_idx < RX_BUF_LEN - 1) {
        if (c >= 'a' && c <= 'z')   /* to upper case */
            c -= 'a' - 'A';
        rx_line[rx_idx++] = c;
    }
}

/* ---- Timer1: square wave ---- */
static void timer1_init(void)
{
    DDRB  |= (1 << DDB7);                                   /* PB7 output */
    TCCR1A = 0;
    TCCR1B = (1 << WGM12) | (1 << CS11) | (1 << CS10);      /* CTC, /64 */
    OCR1A  = (uint16_t)(PERIOD_INIT_MS * TICKS_PER_HALF_MS) - 1;
    TIMSK1 = (1 << OCIE1A);
}

ISR(TIMER1_COMPA_vect)
{
    PINB = (1 << PINB7);            /* toggle PB7 */

    if (ocr_update) {               /* update right after match, no glitch */
        OCR1A = pending_ocr;
        ocr_update = 0;
    }
}

static void set_period(uint16_t ms)
{
    uint16_t ocr = (uint16_t)(ms * TICKS_PER_HALF_MS) - 1;

    cli();
    pending_ocr = ocr;
    ocr_update  = 1;
    sei();
}

/* ---- Timer3: 1 s tick ---- */
static void timer3_init(void)
{
    TCCR3A = 0;
    TCCR3B = (1 << WGM32) | (1 << CS32) | (1 << CS30);      /* CTC, /1024 */
    OCR3A  = 15624;                                         /* 15625 Hz -> 1 s */
    TIMSK3 = (1 << OCIE3A);
}

ISR(TIMER3_COMPA_vect)
{
    if (++seconds >= REPORT_SEC) {
        seconds = 0;
        report_flag = 1;
    }
}

/* ---- Helpers ---- */
static void report_period(void)
{
    char buf[40];
    snprintf(buf, sizeof buf, "PERIOD=%u ms\r\n", period_ms);
    uart_puts(buf);
}

static void handle_command(const char *cmd)
{
    if (strcmp(cmd, "INC") == 0) {
        if (period_ms + STEP_MS <= PERIOD_MAX_MS) {
            period_ms += STEP_MS;
            set_period(period_ms);
            uart_puts("OK ");
        } else {
            uart_puts("MAX ");
        }
        report_period();
    } else if (strcmp(cmd, "DEC") == 0) {
        if (period_ms >= PERIOD_MIN_MS + STEP_MS) {
            period_ms -= STEP_MS;
            set_period(period_ms);
            uart_puts("OK ");
        } else {
            uart_puts("MIN ");
        }
        report_period();
    } else if (strcmp(cmd, "GET") == 0) {
        report_period();
    } else {
        uart_puts("ERR: use INC, DEC, GET\r\n");
    }
}

/* ---- Main ---- */
int main(void)
{
    char cmd[RX_BUF_LEN];

    uart_init();
    timer1_init();
    timer3_init();
    sei();

    uart_puts("Square wave ready. Commands: INC, DEC, GET\r\n");
    report_period();

    for (;;) {
        if (line_ready) {           /* copy line, then free the buffer */
            cli();
            memcpy(cmd, (const char *)rx_line, RX_BUF_LEN);
            line_ready = 0;
            sei();
            handle_command(cmd);
        }

        if (report_flag) {
            report_flag = 0;
            report_period();
        }
    }
}
