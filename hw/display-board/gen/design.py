#!/usr/bin/env python3
"""design: board D's pin tables. Nothing is written; run it to check the tables against each other.

SCREEN is the pin list of the screen. Aaron decided on 2026-12-22 that it may be public (D-55); the seller's datasheet itself
is not copied here.
"""
# what each finger of the screen's 81-way tail is. The tail comes over the board's top edge with its contacts toward the
# board, and contact k of J2 touches finger k: JAE and the screen's maker both number from the right, seen on the contacts
# with the tip down. J2 opens to the top, so its contact 1 is at the left and the odd contacts are the lower row.
FINGER = {
    'VCOM': [1, 81], 'AVEE': [2, 3, 78, 79, 80], 'ELVDD': [4, 77], 'VDD': [7, 51, 52], 'OTP_VDD2': [9],
    'AVDD': [10, 11, 74, 75, 76], 'OVDD': [15], 'VDDI': [17, 18, 55, 56], 'MVDD': [50], 'VGMP': [57], 'VGSP': [58],
    'VREF1': [68], 'VREF3': [69], 'VREF2': [70],
    'VSS': [5, 6, 53, 54], 'AVSS': [12, 13, 71, 72, 73], 'OVSS': [14],
    'MVSS': [19, 22, 25, 28, 31, 34, 37, 40, 43, 46, 49],
    'OTP_PWR': [8], 'EN_EXT_VDD': [59], 'EN_AOI': [64], 'IF_SEL': [65],
    'MIPI_TEST': [16], 'GPIO': [60], 'OCP_OUT': [61], 'SCL': [62], 'SDA': [63], 'IM0': [66], '~{RESET}': [67],
    'A_D3_P': [20], 'A_D3_N': [21], 'A_D0_P': [23], 'A_D0_N': [24], 'A_CLK_P': [26], 'A_CLK_N': [27],
    'A_D1_P': [29], 'A_D1_N': [30], 'A_D2_P': [32], 'A_D2_N': [33],
    'B_D3_P': [35], 'B_D3_N': [36], 'B_D0_P': [38], 'B_D0_N': [39], 'B_CLK_P': [41], 'B_CLK_N': [42],
    'B_D1_P': [44], 'B_D1_N': [45], 'B_D2_P': [47], 'B_D2_N': [48],
}
SCREEN = FINGER                                                 # by contact of J2
STORE = ['C%d' % n for n in range(60, 65)]                      # what the board lives on while it shuts the screen down
LANES = ['%s_%s_%s' % (p, l, s) for p in 'AB' for l in ('D3', 'D0', 'CLK', 'D1', 'D2') for s in 'PN']

# The pod cable, wire by wire, from the left of J1 on this board. The shell's ground pads stand close to the contacts, so a
# contact can get out only on certain sides (gen/README.md): the pairs keep the screen's order and take the contacts where
# one half leaves outward and the other inward, the contacts that cannot get out are ground or share their neighbour's +5 V.
# Three contacts carry the 5 V, because the ready-made cable has thin wires (AWG 40): 0.18 A each at full brightness.
_L = LANES
WIRES = (['POD_EN'] + _L[0:2] + ['GND'] + _L[2:6] + ['GND'] + _L[6:18] + ['GND'] + _L[18:20]
         + ['POD_RESET', '+5V_IN', '+5V_IN', '+5V_IN', 'POD_SDA', 'POD_SCL'])
CABLE_A = {i + 1: net for i, net in enumerate(WIRES)}           # board A's pin. Pin 1 is at the right of J1 here:
CABLE = {31 - n: net for n, net in CABLE_A.items()}             # the same wire is this board's pin 31 - n

assert sorted(n for v in FINGER.values() for n in v) == list(range(1, 82)), 'screen pins'
assert sorted(CABLE) == list(range(1, 31)), 'cable pins'
assert sorted(x for x in CABLE.values() if x in LANES) == sorted(LANES), 'every lane once'
if __name__ == '__main__':
    for n in range(1, 31):
        print('J1.%-3d A.%-3d %s' % (n, 31 - n, CABLE[n]))
