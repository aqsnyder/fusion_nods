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
NAME = 'battery-board'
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
    G.NS = uuid.UUID('4f0d8a52-7c0a-4d3e-9b1f-5d2a90c1e3b7')
    return G


def layout():
    L = _load('layout')
    L.HERE = HERE
    L.BOARD_DIR = BOARD
    L.NAME = NAME
    L.LETTERS = 0.8, 0.8                                   # until its next layout
    L.PCB = os.path.join(BOARD, NAME + '.kicad_pcb')
    L.SCH = os.path.join(BOARD, NAME + '.kicad_sch')
    L.TEMPLATE = os.path.join(HERE, 'board-template.kicad_pcb')
    L.UUID_NS = uuid.UUID('9c2e6b1d-0f57-4e55-8a4c-6b7d1e2f3a48')
    return L
