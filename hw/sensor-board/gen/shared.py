"""shared: the drawing and layout helpers of hw/thermal-adapter/gen, pointed at this board.

The schematic page class, the footprint writer and the board functions were written for board C. They keep their
board's name, folder and origin in module variables, so this file loads them and sets those variables. A change to
them there changes this board's output too: run both boards' checks after one.
"""
import importlib.util
import os
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.normpath(os.path.join(HERE, '..'))
HW = os.path.normpath(os.path.join(BOARD, '..'))
OTHER = os.path.join(HW, 'thermal-adapter', 'gen')
NAME = 'sensor-board'
sys.path[:0] = [os.path.join(HW, 'tools'), OTHER]


def _load(name):
    spec = importlib.util.spec_from_file_location('board_c_' + name, os.path.join(OTHER, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mklib():
    return _load('mklib')


def gen_sch():
    G = _load('gen_sch')
    G.PROJECT = NAME
    G.BOARD = BOARD
    G.ROOT_SCH = os.path.join(BOARD, NAME + '.kicad_sch')
    G.ROOT_UUID = re.search(r'\(uuid "([^"]+)"\)', open(G.ROOT_SCH, encoding='utf-8').read()).group(1)
    G.NS = uuid.UUID('6a1f0e77-2c4b-4f0a-93d5-b0a7c8e4d210')
    return G


def layout():
    L = _load('layout')
    L.HERE = HERE
    L.BOARD_DIR = BOARD
    L.NAME = NAME
    L.PCB = os.path.join(BOARD, NAME + '.kicad_pcb')
    L.SCH = os.path.join(BOARD, NAME + '.kicad_sch')
    L.TEMPLATE = os.path.join(HERE, 'board-template.kicad_pcb')
    L.UUID_NS = uuid.UUID('e2d4b8a6-5f13-4c1e-8b7a-3d9c60f1a5b2')
    return L
