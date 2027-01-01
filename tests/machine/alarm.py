"""Leaving a screen after a long stay must not set off the freeze alarm, and a real freeze still must.   python3 alarm.py BIN"""
import sys
from scenes import *
NOW = 0x20008CA4

for state in (3, 4, 5, 6, 7, 8, 10):
    m = new_machine(sys.argv[1]); scene(m, tg=T); c = m.c; c.wr(0x20008920, 440, 2); c.wr(NOW, m.t); tk(m, 2); screen(m, state); fired = []
    def later(ms): m.t += ms; c.wr(NOW, m.t); c.call(0x800A0278)           # The timer interrupt
    for _ in range(5): tk(m, 1); later(1000)
    c.stubs[0x800A161E] = lambda c: fired.append(1)                        # Draws the report
    screen(m, 1); later(1); false = len(fired); tk(m, 1); later(3500)
    print("screen", state, "false alarms", false, "freeze noticed", len(fired) - false)
