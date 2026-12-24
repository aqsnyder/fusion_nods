"""The update adapter: a Raspberry Pi Pico in the battery's place, which carries questions of the goggle to a computer, and its answers back.

To the goggle it is a piece of memory on the two data lines of the battery's socket; loader/wire.c says what stands where in it. MicroPython looks
after that memory by itself, beside this program (machine.I2CTarget, from version 1.26 on). To the computer it is a serial port, with
tools/update.py on the other side. It understands nothing of what it carries, so it needn't change when an update does.

    python3 tools/update.py adapter     puts this onto a Pico with MicroPython

Pico        plug towards the goggle
VBUS        battery contact, through a Schottky diode that lets the current out of the Pico
GND         ground contact
GP4, GP5    SDA, SCL. The goggle pulls both up to 3.3 V
"""
import micropython
import select
import sys
import time
from machine import I2CTarget, Pin

ANSWER, QUESTION, NUMBER, DATA = 0x0010, 0x0100, 0x01FF, 0x1000
MOST = 0x1000                                   # bytes of an answer's data
MARK = b"\0nod"                                 # begins everything that goes over the serial port, either way

memory = memoryview(bytearray(DATA + MOST))


def answer(line, head):
    """One from the computer: number, bytes and check, 32 bits each, and the bytes. The number is put down last, because the goggle waits for it."""
    line.readinto(head)
    n = int.from_bytes(head[4:8], "little")
    if n > MOST:
        return
    line.readinto(memory[DATA:DATA + n])
    memory[ANSWER + 4:ANSWER + 12] = head[4:12]
    memory[ANSWER:ANSWER + 4] = head[0:4]


def main():
    light = Pin("LED", Pin.OUT, value=1)
    time.sleep(1)                               # in which this program can still be stopped by a Ctrl-C
    micropython.kbd_intr(-1)                    # from here on that one is a byte like any other
    bus = I2CTarget(0, 0x4E, mem=memory, mem_addrsize=16, scl=Pin(5), sda=Pin(4))
    come, go = sys.stdin.buffer, sys.stdout.buffer
    comes = select.poll()
    comes.register(sys.stdin, select.POLLIN)
    head = bytearray(12)
    last = marked = 0
    while True:
        if memory[NUMBER] != last:              # the goggle writes this one last
            last = memory[NUMBER]
            light.toggle()
            go.write(MARK + b"q")
            go.write(memory[QUESTION:NUMBER + 1])
        if comes.poll(1):
            byte = come.read(1)[0]
            marked = marked + 1 if byte == MARK[marked] else int(byte == 0)
            if marked == len(MARK):
                marked = 0
                kind = come.read(1)
                if kind == b"a":
                    answer(come, head)
                elif kind == b"x":              # the computer wants to have the Pico for itself
                    break
    bus.deinit()
    micropython.kbd_intr(3)


main()
