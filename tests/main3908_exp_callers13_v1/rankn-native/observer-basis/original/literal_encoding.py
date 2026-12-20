"""Encode literal native input bytes; no matmul expectations are computed here."""
import math
import struct
def encode(dtype,values):
    if dtype==0:return struct.pack("<"+"f"*len(values),*values)
    if dtype==4:return struct.pack("<"+"d"*len(values),*values)
    if dtype==5:return struct.pack("<"+"e"*len(values),*values)
    if dtype!=6:raise ValueError("unsupported literal dtype")
    out=bytearray()
    for value in values:
        word=struct.unpack("<I",struct.pack("<f",value))[0]
        if (word&0x7f800000)==0x7f800000 and word&0x7fffff:
            result=0x7fc0
        else:
            result=((word+0x7fff+((word>>16)&1))>>16)&0xffff
        out.extend(struct.pack("<H",result))
    return bytes(out)
