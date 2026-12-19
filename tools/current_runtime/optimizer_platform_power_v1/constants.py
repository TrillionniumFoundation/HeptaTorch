#!/usr/bin/env python3
"""Finite positive integer-power operation graph from the MIT Arm v23.01 implementation.

The generator uses only the exact hexadecimal constants and fixed table bytes.
Runtime arithmetic is implemented entirely by the generated HIA functions.
"""
import re,struct
from pathlib import Path
R=Path(__file__).resolve().parent
MASK=(1<<64)-1
def word(x):return struct.unpack('<Q',struct.pack('<d',x))[0]
def value(x):return struct.unpack('<d',struct.pack('<Q',x&MASK))[0]
L=(R/'official-arm/pow-log-data.c').read_text()
LOG=[tuple(float.fromhex(x.strip()) for x in m) for m in re.findall(r'^A\(([^,]+),([^,]+),([^\)]+)\)',L,re.M)]
assert len(LOG)==128
E=(R/'official-arm/exp-data.c').read_text().split('.tab = {',1)[1].split('#elif N == 128',1)[1].split('#elif N == 256',1)[0]
EW=[int(x,16) for x in re.findall(r'0x[0-9a-f]+',E)];assert len(EW)==256
A=[-.5,float.fromhex('0x1.555555555556p-2')*-2,float.fromhex('-0x1.0000000000006p-2')*-2,float.fromhex('0x1.999999959554ep-3')*4,float.fromhex('-0x1.555555529a47ap-3')*4,float.fromhex('0x1.2495b9b4845e9p-3')*-8,float.fromhex('-0x1.0002b8b263fc3p-3')*-8]
C=[float.fromhex(x) for x in ('0x1.ffffffffffdbdp-2','0x1.555555555543cp-3','0x1.55555cf172b91p-5','0x1.1111167a4d017p-7')]
LNHI=float.fromhex('0x1.62e42fefa3800p-1');LNLO=float.fromhex('0x1.ef35793c76730p-45')
INV=float.fromhex('0x1.71547652b82fep0')*128;NH=float.fromhex('-0x1.62e42fefa0000p-8');NL=float.fromhex('-0x1.cf79abc9e3b3ap-47');SHIFT=float.fromhex('0x1.8p52')
