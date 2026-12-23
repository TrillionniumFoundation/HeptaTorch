"""Frozen capacity-boundary complex fill inputs; expected values come only from actual Torch."""
import struct
def generate_plan():
 rows=[]
 for dtype in ("complex64","complex128"):
  for rank in (1,4,5,64):
   for count in (256,257,1025):
    for variant in ("leaf","offset_stride2_alias","overlap_stride0_alias"):
     base_count=count if variant=="leaf"else (2*count+3 if variant=="offset_stride2_alias"else 3)
     stride=2 if variant=="offset_stride2_alias"else 0
     raw=struct.pack("<"+str(2*base_count)+("f"if dtype=="complex64"else"d"),
                     *[v for i in range(base_count)for v in((i%97)-48.5,24.25-(i%71)/2)])
     rows.append({"id":dtype+"-r"+str(rank)+"-n"+str(count)+"-"+variant,
      "dtype":dtype,"rank":rank,"variant":variant,"count":count,
      "base_shape":[1]*(rank-1)+[base_count],"alias_shape":[1]*(rank-1)+[count],
      "alias_strides":[base_count]*(rank-1)+[stride],"storage_offset":1,
      "fill_real":2,"fill_imag":3,"input_hex":raw.hex()})
 return rows
