/*
 * Example_Hardware_11_Serial_Loopback.c - ATmega2560 (Arduino Mega 2560), 16 MHz
 *
 * The microcontroller side of the serial loopback test of Example_Hardware_11_Serial_Loopback.py:
 * every byte that arrives on UART0 is sent back at once, unchanged. The wire between TXD and RXD of the
 * Raspberry Pi is replaced by the microcontroller, so the Python program of the Pi works without changes:
 *
 *      python3 Example_Hardware_11_Serial_Loopback.py /dev/serial0 115200
 *
 * - UART0, 115200 baud, 8N1 (change BAUD if the Pi program uses another speed)
 * - Interrupt driven: the receive interrupt puts the byte into a buffer, the "data register empty" interrupt
 *   sends it back, so the main loop has nothing to do and no byte is lost while another one is being sent
 * - The LED on PB7 (pin 13) changes state at the end of every line (every '\n'): you see the messages arrive
 * - A byte with a framing, parity or overrun error is not echoed (and counted in rx_errors): the Pi then
 *   reports "NO ANSWER" or "DIFFERENT"
 *
 * Wiring (details and the voltage divider: header of Example_Hardware_12_Square_wave_Control.py):
 *   Pi TXD -> RX0 (pin 0), Mega TX0 (pin 1) -> 1 kOhm / 2 kOhm divider -> Pi RXD, GND to GND.
 *   With the USB cable of the Arduino the port is /dev/ttyACM0 (the pins 0 and 1 are the same UART: use one
 *   of the two connections).
 *
 * Build:
 *   avr-gcc -mmcu=atmega2560 -DF_CPU=16000000UL -Os -Wall -o loopback.elf Example_Hardware_11_Serial_Loopback.c
 *   avr-objcopy -O ihex -R .eeprom loopback.elf loopback.hex
 *   avrdude -p m2560 -c wiring -P /dev/ttyACM0 -b 115200 -D -U flash:w:loopback.hex:i
 */

#ifndef F_CPU
#define F_CPU 16000000UL
#endif

#include <avr/io.h>
#include <avr/interrupt.h>
#include <stdint.h>

/* ---- Config ---- */
#define BAUD        115200UL
/* Double speed mode (U2X0): 8 clocks per bit instead of 16. At 115200 baud it gives an error of 2 %
 * (the normal mode gives 3.5 %). */
#define UBRR_VAL    ((F_CPU + 4UL * BAUD) / (8UL * BAUD) - 1)

#define BUF_LEN     64u                 /* a power of 2: the index wraps around with a mask */
#define BUF_MASK    (BUF_LEN - 1u)

/* ---- Shared state ---- */
static volatile uint8_t buf[BUF_LEN];
static volatile uint8_t head;           /* written by the receive interrupt */
static volatile uint8_t tail;           /* written by the transmit interrupt */
static volatile uint8_t rx_errors;      /* bytes lost: framing / parity / overrun / buffer full */

static void uart_init(void)
{
    UBRR0H = (uint8_t)(UBRR_VAL >> 8);
    UBRR0L = (uint8_t)UBRR_VAL;
    UCSR0A = (1 << U2X0);                                   /* double speed */
    UCSR0B = (1 << RXEN0) | (1 << TXEN0) | (1 << RXCIE0);   /* receive interrupt on */
    UCSR0C = (1 << UCSZ01) | (1 << UCSZ00);                 /* 8N1 */
}

/* A byte has arrived */
ISR(USART0_RX_vect)
{
    uint8_t status = UCSR0A;            /* the error flags must be read before the data register */
    uint8_t c = UDR0;                   /* always read it, otherwise the interrupt comes again */
    uint8_t next = (uint8_t)((head + 1u) & BUF_MASK);

    if ((status & ((1 << FE0) | (1 << DOR0) | (1 << UPE0))) || next == tail) {
        rx_errors++;                    /* bad byte, or no room: do not echo it */
        return;
    }

    buf[head] = c;
    head = next;
    UCSR0B |= (1 << UDRIE0);            /* there is something to send: wake the transmit interrupt */

    if (c == '\n')
        PINB = (1 << PINB7);            /* writing 1 to PINx toggles the pin: the LED shows one line */
}

/* The transmitter is ready for the next byte */
ISR(USART0_UDRE_vect)
{
    if (head == tail) {                 /* nothing left: stop this interrupt until the next byte */
        UCSR0B &= (uint8_t)~(1 << UDRIE0);
        return;
    }
    UDR0 = buf[tail];
    tail = (uint8_t)((tail + 1u) & BUF_MASK);
}

int main(void)
{
    DDRB |= (1 << DDB7);                /* PB7 (LED) output */
    uart_init();
    sei();

    for (;;) {
        /* everything happens in the interrupts */
    }
}
