"""shared: the drawing and layout helpers of hw/thermal-adapter/gen, pointed at one of the small boards.

The schematic page class, the footprint writer and the board functions were written for board C's bench adapter. They
keep their board's name, folder and origin in module variables, so this file loads them and sets those variables. The
thermal flex, the camera flex and the LED boards all use it. A change to the helpers changes every board's output: run
the checks of all of them after one.
"""
import importlib.util
import os
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, '..', '..'))
OTHER = os.path.join(HW, 'thermal-adapter', 'gen')
sys.path[:0] = [os.path.join(HW, 'tools'), OTHER]
NS = uuid.UUID('b2f1f0d4-6f0e-4f43-9f0b-2f7f3f4a6c55')
TAIL_ORIGIN = 1.45                              # the tail footprint's origin is the middle of its contacts, this far from the tip


def _load(name):
    spec = importlib.util.spec_from_file_location('board_c_' + name, os.path.join(OTHER, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def folder(board):
    return os.path.join(HW, board)


def mklib():
    return _load('mklib')


def gen_sch(board):
    G = _load('gen_sch')
    G.PROJECT = board
    G.BOARD = folder(board)
    G.ROOT_SCH = os.path.join(G.BOARD, board + '.kicad_sch')
    G.ROOT_UUID = re.search(r'\(uuid "([^"]+)"\)', open(G.ROOT_SCH, encoding='utf-8').read()).group(1)
    G.NS = uuid.uuid5(NS, 'schematic ' + board)
    return G


def layout(board):
    L = _load('layout')
    L.BOARD_DIR = folder(board)
    L.HERE = os.path.join(L.BOARD_DIR, 'gen')
    L.NAME = board
    L.PCB = os.path.join(L.BOARD_DIR, board + '.kicad_pcb')
    L.SCH = os.path.join(L.BOARD_DIR, board + '.kicad_sch')
    L.TEMPLATE = os.path.join(L.HERE, 'board-template.kicad_pcb')
    L.UUID_NS = uuid.uuid5(NS, 'layout ' + board)
    L.FACE = {}                                                 # board C's own list of which way its parts face
    return L
