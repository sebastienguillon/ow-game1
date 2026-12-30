"""The files of assets/paris: Godot's own format for stored values, packed with zlib. ParisMap.read() reads them in the game."""
import struct
import zlib

import numpy as np


def variant(v):
    """A value as bytes_to_var() reads it."""
    pad = lambda b: b + b"\0" * (-len(b) % 4)
    if isinstance(v, dict):
        return struct.pack("<II", 27, len(v)) + b"".join(variant(k) + variant(w) for k, w in v.items())
    if isinstance(v, str):
        b = v.encode()
        return struct.pack("<II", 4, len(b)) + pad(b)
    if isinstance(v, int):
        return struct.pack("<Ii", 2, v)
    if isinstance(v, bytes):
        return struct.pack("<II", 29, len(v)) + pad(v)
    kind, a = v
    a = np.asarray(a)
    code, width, dtype = {"int": (30, 1, "<i4"), "float": (32, 1, "<f4"), "vector2": (35, 2, "<f4"), "vector3": (36, 3, "<f4"), "color": (37, 4, "<f4")}[kind]
    a = a.astype(dtype).reshape(-1, width)
    return struct.pack("<II", code, len(a)) + a.tobytes()


def save(path, data):
    """data: from variant(). Returns the size of the file."""
    packed = struct.pack("<I", len(data)) + zlib.compress(data, 9)
    with open(path, "wb") as f:
        f.write(packed)
    return len(packed)


def read(path, kinds=False):
    """The opposite of save(). With kinds, every list comes with its kind, as variant() wants it: ("vector3", numbers)."""
    with open(path, "rb") as f:
        b = zlib.decompress(f.read()[4:])
    at = 0

    def take(form):
        nonlocal at
        at += struct.calcsize(form)
        return struct.unpack_from(form, b, at - struct.calcsize(form))

    def value():
        nonlocal at
        kind, n = take("<Ii")
        if kind == 2:
            return n
        if kind == 27:
            return {value(): value() for _ in range(n)}
        size, dtype, name = {4: (n, None, ""), 29: (n, None, ""), 30: (n * 4, "<i4", "int"), 32: (n * 4, "<f4", "float"), 35: (n * 8, "<f4", "vector2"), 36: (n * 12, "<f4", "vector3"), 37: (n * 16, "<f4", "color")}[kind]
        raw = b[at:at + size]
        at += size + -size % 4
        if dtype is None:
            return raw.decode() if kind == 4 else raw
        numbers = np.frombuffer(raw, dtype)
        return (name, numbers) if kinds else numbers
    return value()
