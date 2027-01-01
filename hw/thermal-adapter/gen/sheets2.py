"""sheets2: the Boson core sheet and the Buffers and host sheet (gen_sch.py imports them)."""
import gen_sch as G
from gen_sch import Page, TOP, TI, PANA, WE, m
import design as X

FP_PACK = 'Resistor_SMD:R_Array_Convex_4x0402'


def boson_net(sig):
    return sig if sig.startswith(('CMOS_', 'USB_')) else 'BOSON_' + sig


# ================================================================ sheet 2: Boson core
def boson_sheet(page):
    g = Page('Boson core', 'boson.kicad_sch', page, (
        'The core\'s 80 pin connector, its decoupling,', 'the reset driver and the EXT_SYNC transceiver.'))
    J1 = dict(lib_id='fn_connectors:Boson_Core_80pin', value='Boson / Boson+',
              footprint='fn_connectors:Hirose_DF40HC(4.0)-80DS-0.4V_Boson', mpn='DF40HC(4.0)-80DS-0.4V(51)',
              mfr='Hirose')
    g.add('J1', unit=1, **J1)
    g.add('J1', unit=2, **J1)
    g.cap('C15', '10u')
    g.cap('C16', '1u')
    g.cap('C17', '100n')
    g.cap('C18', '100n')
    g.res('R14', '100R')
    g.res('R16', '10k')
    g.add('U11', '74xGxx:74LVC1G07', '74LVC1G07', 'Package_TO_SOT_SMD:SOT-23-5', 'SN74LVC1G07DBVR', TI)
    g.res('R17', '10k')
    g.cap('C19', '100n')
    g.add('U9', 'Logic_LevelTranslator:SN74LVC1T45DBV', 'SN74LVC1T45', 'Package_TO_SOT_SMD:SOT-23-6',
          'SN74LVC1T45DBVR', TI)
    g.res('R18', '100R')
    g.res('R19', '10k')
    g.res('R22', '100k')
    g.res('R23', '100k')
    g.cap('C20', '100n')
    for i in (1, 2):
        g.add('H%d' % i, 'Mechanical:MountingHole', 'M3 slot', 'fn_mechanicals_misc:MountingSlot_M3_3.2x5.2mm',
              in_bom=False)
    for i in (1, 2, 3):
        g.add('FID%d' % i, 'Mechanical:Fiducial', 'Fiducial', 'Fiducial:Fiducial_1mm_Mask2mm', in_bom=False)

    # ---- connector
    g.block(8, TOP, 100, 68, 'BOSON CORE CONNECTOR',
            'J1 is the Hirose mate (4.0 mm stack). Pin numbers and names are FLIR\'s. Every I/O is 1.8 V: 1.98 V maximum')
    j = g.put('J1', 56, 46, unit=1)
    for sig, n in X.BOSON.items():
        p = g.pin(j, str(n))
        if sig.startswith('CMOS_'):
            g.w(p, (p[0] + 4, p[1]))
            g.gl(sig, (p[0] + 4, p[1]), 'right', 'output')
    for sig in ('USB_D_P', 'USB_D_N'):
        p = g.pin(j, str(X.BOSON[sig]))
        g.w(p, (40, p[1]))
        g.gl(sig, (40, p[1]), 'left')
    p = g.pin(j, str(X.BOSON['USB_VBUS']))
    e = g.horiz('R14', 29, p[1])
    g.w(e, p)
    g.w((29, p[1]), (26, p[1]))
    g.rail('VBUS', (26, p[1]))
    for sig, shape in (('UART_SIN', 'input'), ('UART_SOUT', 'output'), ('RESET', 'input'), ('EXT_SYNC', 'bidirectional')):
        p = g.pin(j, str(X.BOSON[sig]))
        g.w(p, (40, p[1]))
        g.gl(boson_net(sig) + ('_N' if sig == 'RESET' else ''), (40, p[1]), 'left', shape)
    p = g.pin(j, str(X.BOSON['GPIO2']))
    g.w(p, (32, p[1]))
    g.lab('BOSON_GPIO2', (38, p[1]))
    g.w((29, p[1]), (26, p[1]))
    g.horiz('R16', 29, p[1])
    g.rail('+1V8', (26, p[1]))
    v = g.pin(j, '2')
    RAIL = v[1] - 3
    g.w(v, (v[0], RAIL), (24, RAIL))
    g.gl('+3V3_BOSON', (24, RAIL), 'left', 'input')
    for ref, x in (('C15', 30), ('C16', 34), ('C17', 38), ('C18', 42)):
        g.shunt(ref, x, RAIL)
    g.gnd(g.pin(j, '1'))
    j2 = g.put('J1', 84, 46, unit=2, fields='below', value=False)
    g.note('C15 to C18 on the bottom side, under pins 2 to 8.\n'
           'R14: pin 15 only senses VBUS (0.13 mA).\n'
           'R16: FLIR asks for 4.7 k to 10 k up on pin 58.\n'
           'The core\'s pull-up on UART_SIN (R15) and its\n'
           'driver are on the Buffers and host sheet.', 10, 58)
    g.note('Unit 2: pins the board does not use.\nFLIR: leave unused signals open.', 72, 60)

    # ---- reset
    g.block(104, TOP, 158, 40, 'RESET DRIVER',
            'Open drain, 1.8 V. The core\'s reset pin must float during boot: no pull-up, no pull-down')
    u = g.put('U11', 130, 31, fields='br')
    a, y = g.pin(u, '2'), g.pin(u, '4')
    vcc = g.pin(u, '5')
    R = vcc[1] - 2
    g.w((114, R), (136, R))
    g.w(vcc, (vcc[0], R))
    g.rail('+1V8', (122, R))
    g.w((114, R), (114, R + 0.5))
    e = g.vert('R17', 114, R + 0.5)
    g.w(e, (114, a[1]))
    g.w((112, a[1]), a)
    g.gl('HOST_RESET_N', (112, a[1]), 'left', 'input')
    g.shunt('C19', 136, R)
    g.gnd(g.pin(u, '3'))
    g.w(y, (146, y[1]))
    g.gl('BOSON_RESET_N', (146, y[1]), 'right', 'output')
    g.testpoint('RESET_N', (143, y[1]))

    # ---- EXT_SYNC
    g.block(104, 44, 158, 70, 'EXT_SYNC TRANSCEIVER',
            'HOST_SYNC_DIR high (R19): core to host. Low: host to core (the core as sync slave)')
    u = g.put('U9', 132, 58, fields='bl')
    a, b, d = g.pin(u, 'A'), g.pin(u, 'B'), g.pin(u, 'DIR')
    va, vb = g.pin(u, 'VCCA'), g.pin(u, 'VCCB')
    R = va[1] - 2
    g.w(va, (va[0], R), (vb[0], R), vb)
    g.w((vb[0], R), (140, R))
    g.w((va[0] + 1, R), (va[0] + 1, R - 0.5))
    g.pwr('+1V8', (va[0] + 1, R - 0.5))
    g.shunt('C20', 140, R)
    g.gnd(g.pin(u, 'GND'))
    g.w((118, a[1]), a)
    g.gl('BOSON_EXT_SYNC', (118, a[1]), 'left')
    g.w((121, a[1]), (121, a[1] + 1.5))
    g.gnd(g.vert('R23', 121, a[1] + 1.5))
    g.w(d, (126, d[1]), (126, 68), (112, 68))
    g.gl('HOST_SYNC_DIR', (112, 68), 'left', 'input')
    e = g.vert('R19', 114, 64.5)
    g.w(e, (114, 68))
    g.pwr('+1V8', (114, 64.5))
    g.w(b, (138, b[1]))
    e = g.horiz('R18', 138, b[1], fields='below')
    g.w(e, (148, b[1]))
    g.gl('HOST_EXT_SYNC', (148, b[1]), 'right')
    g.w((145, b[1]), (145, b[1] + 0.5))
    g.gnd(g.vert('R22', 145, b[1] + 0.5))

    # ---- mechanical parts
    g.block(104, 74, 158, 92, 'MOUNTING AND FIDUCIALS',
            'H1, H2: M3 slots on J2\'s long axis for the adapter card\'s standoffs (spacing not yet measured)')
    for i in (1, 2):
        g.put('H%d' % i, 112 + 10 * (i - 1), 84, fields='below')
    for i in (1, 2, 3):
        g.put('FID%d' % i, 134 + 8 * (i - 1), 84, fields='below')

    g.callout('CRITICAL: CHECK J1 AGAINST A CORE BEFORE PLUGGING ONE IN\n'
              'J1\'s pads carry FLIR\'s pin numbers, placed from the rear view in the Boson datasheet (figure 5), '
              'not from a part in hand. If its two rows were swapped, 3V3 would land on the core\'s ground pins. '
              'With no core fitted, power the board and measure at J1: pads 2, 4, 6, 8 at 3.3 V, pads 1, 3, 5, 7 '
              'at 0 V. On the core, pins 1, 3, 5, 7 are the ones with continuity to its metal frame. Hold core and '
              'board as they will mate and confirm that those corners meet. A used Boson 320 goes on first; '
              'the Boson+ only after that (CLAUDE.md: connecting anything new to a Boson+).', 8, 72, 46, 'critical')
    g.callout('BRING-UP: FIRST POWER WITH A CORE\n'
              'JP2 open, core plugged in, then the JP2 shunt on 1-2. D1 lights, the core draws about 0.15 A (320) '
              'at JP3 and its shutter clicks within a few seconds. HOST_PCLK then runs at 27 MHz once the CMOS '
              'output is enabled over USB or UART. EXT_SYNC is off by default; set the sync mode before driving '
              'HOST_SYNC_DIR low.', 56, 72, 44, 'bringup')
    return g


# ================================================================ sheet 3: Buffers and host
def host_sheet(page):
    g = Page('Buffers and host', 'host.kicad_sch', page, (
        '1.8 V buffers between the core and the host,', 'series termination, and the Samtec QTE to the',
        'Ti180 kit\'s FMC to QSE adapter card (QSE1).'))
    for ref in X.BUFFERS:
        g.add(ref, 'Logic_LevelTranslator:SN74AVC8T245PW', 'SN74AVC8T245', 'Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm',
              'SN74AVC8T245PWR', TI)
    for i in range(1, 7):
        g.add('RN%d' % i, 'Device:R_Pack04', '33R', FP_PACK, 'EXB-28V330JX', PANA)
    for i in range(24, 30):
        g.cap('C%d' % i, '100n')
    g.add('J2', 'fn_connectors:Samtec_QTE-020-01-x-D-A', 'QTE-020-01-F-D-A',
          'fn_connectors:Samtec_QTE-020-01-x-D-A', 'QTE-020-01-F-D-A', 'Samtec')
    g.add('U10', 'Logic_LevelTranslator:SN74LVC1T45DBV', 'SN74LVC1T45', 'Package_TO_SOT_SMD:SOT-23-6',
          'SN74LVC1T45DBVR', TI)
    g.res('R15', '10k')
    g.res('R20', '10k')
    g.res('R21', '10k')
    g.res('R25', '10k')
    g.cap('C30', '100n')

    # ---- buffers
    g.block(8, TOP, 68, 92, 'CORE TO HOST BUFFERS',
            'A = core, B = host, both at +1V8. 33 ohm at each output. Off (high impedance) when the core rail is off')
    capn, packn = 24, 1
    for k, (ref, chans) in enumerate(X.BUFFERS.items()):
        cy = 30 + 23 * k
        u = g.put(ref, 38, cy, fields='bl')
        va = g.pin(u, 'VCCA')
        vb1, vb2 = g.pin(u, '24'), g.pin(u, '23')
        R = va[1] - 3
        d = g.pin(u, 'DIR')
        g.w(d, (d[0] - 2, d[1]), (d[0] - 2, R), (va[0], R), va)
        g.w((va[0], R), (vb2[0] + 14.5, R))
        g.w(vb1, (vb1[0], R))
        g.w(vb2, (vb2[0], R))
        g.w((va[0] + 1.5, R), (va[0] + 1.5, R - 0.5))
        g.pwr('+1V8', (va[0] + 1.5, R - 0.5))
        for x in (vb2[0] + 10, vb2[0] + 14.5):
            g.shunt('C%d' % capn, x, R)
            capn += 1
        oe = g.pin(u, '22')
        g.w(oe, (oe[0] + 1, oe[1]))
        g.lab('BUF_OE_N', (oe[0] + 1, oe[1]))
        g.gnd(g.pin(u, '11'))
        spare = []
        for half in (0, 1):
            pack = g.put('RN%d' % packn, 53, cy + 4 * half, 270, fields='above' if half == 0 else 'below')
            packn += 1
            ends = {}
            for n, pp in pack.pins.items():
                x, y = pp['at'][0] / G.U, pp['at'][1] / G.U
                ends.setdefault(round(y, 2), []).append((x, y))
            for i in range(4):
                ch = half * 4 + i
                sig = chans[ch]
                apin, bpin = g.pin(u, 'A%d' % (ch + 1)), g.pin(u, 'B%d' % (ch + 1))
                row = sorted(ends[round(bpin[1], 2)])
                if sig is None:
                    spare.append(apin)
                    g.nc(bpin)
                    for e in row:
                        g.nc(e)
                    continue
                g.w((apin[0] - 3, apin[1]), apin)
                g.gl(boson_net(sig), (apin[0] - 3, apin[1]), 'left', 'input')
                g.w(bpin, row[0])
                g.w(row[1], (row[1][0] + 2, row[1][1]))
                g.gl(X.HOST_NAME[sig], (row[1][0] + 2, row[1][1]), 'right', 'output')
        if spare:
            x = spare[0][0] - 2
            for s in spare:
                g.w(s, (x, s[1]))
            g.w((x, spare[0][1]), (x, spare[-1][1]))
            g.horiz('R25', x - 3, spare[0][1], fields='above')
            g.w((x - 3, spare[0][1]), (x - 4, spare[0][1]))
            g.gnd((x - 4, spare[0][1]))
    g.note('U8: three spare channels,\ninputs held low by R25.', 10, 70)

    # ---- host connector
    g.block(72, TOP, 136, 66, 'HOST CONNECTOR',
            'J2 plugs into QSE1 (J1) of Efinix\'s FMC to QSE adapter card, pin n to pin n. Set the kit\'s banks to 1.8 V')
    j = g.put('J2', 104, 43)
    for n in range(1, 41):
        p = g.pin(j, str(n))
        left = n % 2 == 1
        dx = -1 if left else 1
        g.w(p, (p[0] + 4 * dx, p[1]))
        if n in X.HOST_GND:                          # a ground symbol here would touch the wire of the next pin
            g.gl('GND', (p[0] + 4 * dx, p[1]), 'left' if left else 'right', 'passive')
            continue
        net = X.HOST[n]
        shape = {'+3V3_HOST': 'passive', '+5V_HOST': 'output', 'HOST_PWR_EN': 'output', 'HOST_RESET_N': 'output',
                 'HOST_UART_RX': 'output', 'HOST_SYNC_DIR': 'output', 'HOST_EXT_SYNC': 'bidirectional'}.get(net, 'input')
        g.gl(net, (p[0] + 4 * dx, p[1]), 'left' if left else 'right', shape)
    g.gnd(g.pin(j, 'G1'))
    g.note('+3V3_HOST: the adapter card\'s 3V3_B,\nnot used, on a test point only.\n+5V_HOST: its 5V_B boost,\none source for JP1.', 74, 24)
    g.note('Pins 32, 34, 37 to 40 have 10 k to VADJ\non the adapter card. Set VADJ to 1.8 V.', 116, 60)

    # ---- UART into the core
    g.block(72, 70, 136, 92, 'UART INTO THE CORE', 'U10 drives the core\'s UART_SIN; R15 is the pull-up FLIR asks for')
    u = g.put('U10', 104, 83, mirror='y', fields='bl')
    a, b, d = g.pin(u, 'A'), g.pin(u, 'B'), g.pin(u, 'DIR')
    va, vb = g.pin(u, 'VCCA'), g.pin(u, 'VCCB')
    R = va[1] - 2
    g.w((90, R), (118, R))
    g.w(va, (va[0], R))
    g.w(vb, (vb[0], R))
    g.w((va[0] - 1, R), (va[0] - 1, R - 0.5))
    g.pwr('+1V8', (va[0] - 1, R - 0.5))
    g.w((90, R), (90, R + 0.5))
    e = g.vert('R21', 90, R + 0.5)
    g.w(e, (90, b[1]))
    g.w((86, b[1]), b)
    g.gl('HOST_UART_RX', (86, b[1]), 'left', 'input')
    g.w((112, R), (112, R + 0.5))
    e = g.vert('R15', 112, R + 0.5)
    g.w(e, (112, a[1]))
    g.w(a, (116, a[1]))
    g.gl('BOSON_UART_SIN', (116, a[1]), 'right', 'output')
    g.shunt('C30', 118, R)
    g.w(d, (d[0] + 1, d[1]), (d[0] + 1, d[1] + 0.5))
    g.gnd((d[0] + 1, d[1] + 0.5))
    g.gnd(g.pin(u, 'GND'))

    # ---- enable and test points
    g.block(140, TOP, 160, 92, 'ENABLE, TEST POINTS', 'Bare 1 mm pads')
    g.w((144, 24), (152, 24))
    g.lab('BUF_OE_N', (144, 24))
    g.w((152, 24), (152, 24.5))
    g.gnd(g.vert('R20', 152, 24.5))
    g.testpoint('OE_N', (150, 24))
    nets = ['+3V3_HOST', 'HOST_PCLK', 'HOST_VSYNC', 'HOST_HSYNC', 'HOST_VALID', 'HOST_D0', 'HOST_UART_TX',
            'HOST_UART_RX', 'HOST_EXT_SYNC']
    for i, net in enumerate(nets):
        y = 36 + 6 * i
        g.testpoint(net.replace('HOST_', ''), (145, y))
        g.w((145, y), (147, y))
        g.gl(net, (147, y), 'right', 'passive')

    g.callout('CAUTION: 1.8 V BANKS ON THE KIT\n'
              'Before J2 is plugged in, set the kit\'s bank jumpers J10 and J11 (banks 2A to 2C, 3B and 3C) and '
              'FMC_VADJ to 1.8 V. The buffers stand 3.6 V on the host side, so a wrong jumper does not reach the '
              'core, but the FPGA would then read 1.8 V levels against a 3.3 V bank.', 8, 96, 38, 'caution')
    g.callout('HOST PIN MAP\n'
              'PCLK is on a clock-capable pin of bank 3B (%s). The map follows the board\'s '
              'routing; it is the HOST table in gen/design.py, with the FPGA ball for every pin, and the README '
              'has it as a table for the gateware.' % X.FPGA[{n: p for p, n in X.HOST.items()}['HOST_PCLK']][1],
              48, 96, 38, 'info')
    return g
