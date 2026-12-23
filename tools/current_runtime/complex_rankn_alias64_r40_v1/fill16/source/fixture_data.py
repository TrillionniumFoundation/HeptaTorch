"""Frozen complex fill inputs; no expected values are computed here."""
import struct
def generate_plan():
 rows=[]
 for dtype in ("complex64","complex128"):
  for rank in (1,4,5,64):
   for variant in ("leaf","offset_stride2_alias"):
    raw=struct.pack("<24"+("f"if dtype=="complex64"else"d"),*[v for i in range(12)for v in(i-5.5,3.25-i/2)])
    rows.append({"id":dtype+"-r"+str(rank)+"-"+variant,"dtype":dtype,"rank":rank,"variant":variant,
     "base_shape":[1]*(rank-1)+[12],"alias_shape":[1]*(rank-1)+[3],"alias_strides":[12]*(rank-1)+[2],
     "storage_offset":1,"fill_real":2,"fill_imag":3,"input_hex":raw.hex()})
 return rows
