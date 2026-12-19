"""Explicit HTINSP01 metadata requests; the original HTORCH03 packet code remains whole."""
import struct
from wire import Payload,packet,parse
def inspection(handle,*,opcode=96,query=2,reserved=(0,0,0,0,0),version=1,count=1,declared_size=96,magic=b"HTINSP01"):
    if len(magic)!=8 or len(reserved)!=5:raise ValueError("complete versioned frame")
    return magic+struct.pack("<3Q",count,declared_size,version)+struct.pack("<8Q",opcode,handle,query,*reserved)
