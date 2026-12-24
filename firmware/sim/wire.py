"""The adapter's own program (adapter/main.py) and the computer's own (tools/update.py), between the simulated goggle and sim/run.py.

Each of the two runs in a thread, but only one at a time and only when it is its turn: until it has nothing to do any more. So the whole thing goes
the same way every time. What MicroPython has and Python hasn't is made up here, after its documentation and its source (version 1.26).
"""
import builtins
import contextlib
import io
import os
import pathlib
import random
import struct
import sys
import threading
import types

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Stopped(BaseException):
    """The program is ended from outside, wherever it is"""


class Program(threading.Thread):
    def __init__(self, does):
        super().__init__(daemon=True)
        self.does, self.go, self.rests = does, threading.Semaphore(0), threading.Semaphore(0)
        self.ends, self.result, self.said, self.over = False, None, io.StringIO(), False
        self.start()

    def run(self):
        self.go.acquire()
        try:
            self.result = self.does()
        except Stopped:
            pass
        except SystemExit as e:
            self.result = e.code
        except Exception as e:
            self.result = e
        self.over = True
        self.rests.release()

    def turn(self):                                         # from outside: it may run until it has nothing to do
        if not self.over:
            with contextlib.redirect_stdout(self.said):
                self.go.release()
                self.rests.acquire()

    def rest(self):                                         # from inside: nothing to do
        self.rests.release()
        self.go.acquire()
        if self.ends:
            raise Stopped

    def stop(self):
        self.ends = True
        self.turn()


class Usb:
    """The bytes on their way in one direction"""

    def __init__(self):
        self.bytes = bytearray()

    def take(self, n):
        out, self.bytes = bytes(self.bytes[:n]), self.bytes[n:]
        return out


class Pico:
    def __init__(self, to_pico, to_computer):
        self.to_pico, self.to_computer, self.target, self.lights = to_pico, to_computer, None, 0
        code = compile((ROOT / "adapter/main.py").read_text(), "adapter/main.py", "exec")
        modules = self.modules()

        def imports(name, *_):
            return modules[name]
        self.program = Program(lambda: exec(code, {"__name__": "__main__", "__builtins__": {**vars(builtins), "__import__": imports}}))

    def modules(self):
        me = self

        class Target:
            """extmod/machine_i2c_target.c: an address, its high byte first, and then bytes from there on, round and round"""
            def __init__(self, number, address, *, mem, mem_addrsize, scl, sda):
                assert (number, address, mem_addrsize, scl.n % 4, sda.n % 4) == (0, 0x4E, 16, 1, 0)
                self.mem, self.at, me.target = mem, 0, self

            def message(self, out, n):
                for i, b in enumerate(out):
                    if i < 2:
                        self.at = (self.at << 8 | b) & 0xffff if i else b
                    else:
                        self.mem[self.at % len(self.mem)] = b
                        self.at += 1
                back = bytes(self.mem[(self.at + i) % len(self.mem)] for i in range(n))
                self.at += n
                return back

            def deinit(self):
                me.target = None

        class Pin:
            OUT = 1

            def __init__(self, n, mode=None, value=None):
                self.n = n

            def toggle(self):
                me.lights += 1

        class Poll:
            def register(self, stream, events):
                assert events == 1

            def poll(self, ms):
                if not me.to_pico.bytes:
                    me.program.rest()
                return [(None, 1)] if me.to_pico.bytes else []

        class In:
            def read(self, n):
                while len(me.to_pico.bytes) < n:
                    me.program.rest()
                return me.to_pico.take(n)

            def readinto(self, to):
                to[:] = self.read(len(to))
                return len(to)

        class Out:
            def write(self, data):
                me.to_computer.bytes += data
                return len(data)

        return {"micropython": types.SimpleNamespace(kbd_intr=lambda c: None), "machine": types.SimpleNamespace(I2CTarget=Target, Pin=Pin),
                "select": types.SimpleNamespace(poll=Poll, POLLIN=1), "time": types.SimpleNamespace(sleep=lambda s: None),
                "sys": types.SimpleNamespace(stdin=types.SimpleNamespace(buffer=In()), stdout=types.SimpleNamespace(buffer=Out()))}


class Port:
    """pyserial's Serial, as far as tools/update.py uses it"""

    def __init__(self, come, go):
        self.come, self.go, self.program = come, go, None

    @property
    def in_waiting(self):
        return len(self.come.bytes)

    def read(self, n):
        if not self.come.bytes:
            self.program.rest()
        return self.come.take(n)

    def write(self, data):
        self.go.bytes += data


class Desk:
    """All of it, and the goggle at the other end of a pipe"""

    def __init__(self, goggle, seed=1):
        self.goggle, self.dice = goggle, random.Random(seed)
        self.to_pico, self.to_computer = Usb(), Usb()
        self.pico = Pico(self.to_pico, self.to_computer)
        self.messages = 0
        self.pico.program.turn()                            # it begins as soon as it is plugged into the computer

    def read(self, n):
        out = b""
        while len(out) < n:
            more = os.read(self.goggle, n - len(out))
            if not more:
                raise EOFError("the goggle is gone")
            out += more
        return out

    def message(self, verdict=0):
        """One on the I2C bus. Pico and computer get their turns now and then, so an answer is sometimes there at once and sometimes later"""
        n, m = struct.unpack("<HH", self.read(4))
        out = self.read(n)
        os.write(self.goggle, bytes([verdict]) + self.pico.target.message(out, m))
        self.messages += 1

    def turns(self, computer=None):
        for program in (self.pico.program, computer, self.pico.program):
            if program and self.dice.random() < 0.5:
                program.turn()
            if program and isinstance(program.result, Exception):
                raise program.result

    def runs(self, *arguments, until=None):
        """tools/update.py, from its beginning to its end, or until so many messages have gone by: what it gives back, and what it has said"""
        import update
        port = Port(self.to_computer, self.to_pico)
        self.to_computer.bytes.clear()                      # nobody has read that, so the Pico has thrown it away
        program = port.program = Program(lambda: update.main([str(a) for a in arguments], port))
        n = 0
        while not program.over:
            self.message()
            self.turns(program)
            n += 1
            if n == until:                                  # Ctrl-C, in the middle of something
                program.stop()
                if self.to_pico.bytes:
                    del self.to_pico.bytes[self.dice.randrange(len(self.to_pico.bytes)):]
                return None, program.said.getvalue()
        while self.to_pico.bytes:                           # what it has said last still gets there
            self.pico.program.turn()
        return program.result, program.said.getvalue()

    def battery(self):
        """Pull the plug, put the battery back, look which program starts, and connect the adapter again"""
        self.message(1)
        return struct.unpack("<i", self.read(4))[0]

    def end(self):
        self.message(2)
