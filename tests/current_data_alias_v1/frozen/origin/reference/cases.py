"""Frozen independent is_contiguous memory-format observations; no candidate imports."""
import itertools, json, hashlib
DTYPES={0:("float32",4),1:("bool",1),2:("int64",8),4:("float64",8),5:("float16",2),6:("bfloat16",2)}
PATTERNS={
0:[0,0x80000000,0x3f800000,0xbf000000,0x7f800000,0xff800000,0x7fc00123,0xffc00456,0x7f800001,0xff800001,0x00800000,1],
1:[0,1,1,0],
2:[0,1,0xffffffffffffffff,0x7fffffffffffffff,0x8000000000000000,0x20000000000001],
4:[0,0x8000000000000000,0x3ff0000000000000,0xbfe0000000000000,0x7ff0000000000000,0xfff0000000000000,0x7ff8000000000123,0xfff8000000000456,0x7ff0000000000001,0xfff0000000000001,1],
5:[0,0x8000,0x3c00,0xb800,0x7c00,0xfc00,0x7e23,0xfe56,0x7c01,0xfc01,1],
6:[0,0x8000,0x3f80,0xbf00,0x7f80,0xff80,0x7fc1,0xffc2,0x7f81,0xff81,1]}
GEOMETRIES=[
("scalar",[],[],2),("line",[7],[1],2),("line-gap",[7],[2],1),("line-overlap",[7],[0],2),("line-empty",[0],[7],3),
("matrix-C",[2,3],[3,1],2),("matrix-F",[2,3],[1,2],2),("matrix-gap",[2,3],[8,2],1),
("matrix-overlap",[2,3],[1,1],2),("matrix-singleton-zero",[1,3],[0,1],2),("matrix-empty",[0,3],[7,2],3),
("rank3-C",[2,3,4],[12,4,1],1),("rank3-permuted",[2,3,4],[1,8,2],2),("rank3-broadcast",[2,3,4],[0,4,1],2),
("rank3-singletons",[1,3,1],[0,1,0],1),("rank3-empty",[2,0,4],[10,4,1],3),
("rank4-C",[2,3,2,4],[24,8,4,1],2),("rank4-channels-last",[2,3,2,4],[24,1,12,3],1),
("rank4-F",[2,3,2,4],[1,2,6,12],2),("rank4-permuted",[2,3,2,4],[4,8,24,1],1),
("rank4-gap",[2,3,2,4],[48,16,8,2],3),("rank4-overlap",[2,3,2,4],[1,1,1,1],2),
("rank4-broadcast",[2,3,2,4],[0,0,0,0],2),
("N1HW-C",[2,1,3,4],[12,12,4,1],2),("N1HW-CL",[2,1,3,4],[12,1,4,1],2),
("NC11-C",[2,3,1,1],[3,1,1,1],1),("NC11-CL",[2,3,1,1],[3,1,3,3],1),
("N111",[2,1,1,1],[1,1,1,1],1),("N111-ambiguous",[2,1,1,1],[1,100,7,0],2),
("empty-N",[0,3,2,4],[100,9,3,1],3),("empty-C",[2,0,2,4],[100,9,3,1],3),
("empty-H",[2,3,0,4],[100,9,3,1],3),("empty-W",[2,3,2,0],[100,9,3,1],3),
("empty-all",[0,0,0,0],[1,1,1,1],3)]

# Separate query inputs, never expected booleans.
GEOMETRIES += [
("line-singleton-zero",[1],[0],2),("line-singleton-large",[1],[65535],2),
("line-empty-zero",[0],[0],2),("line-empty-one",[0],[1],2),
("matrix-all-one",[1,1],[0,65535],2),("matrix-one-empty",[1,0],[65535,0],2),
("rank3-all-one",[1,1,1],[0,65535,7],2),
("rank4-all-one-zero",[1,1,1,1],[0,0,0,0],2),
("rank4-all-one-mixed",[1,1,1,1],[65535,0,7,111],2),
("rank4-singleton-C-zero",[2,1,3,4],[12,0,4,1],2),
("rank4-singleton-HW-zero",[2,3,1,1],[3,1,0,0],2),
("rank4-singleton-NCH",[1,1,1,4],[0,0,0,1],2),
("rank4-N-only-gap",[2,1,1,1],[2,0,0,0],2),
("rank4-C-only-gap",[1,3,1,1],[0,2,0,0],2),
("rank4-permuted-HW",[2,3,4,2],[24,8,1,4],2),
("rank4-permuted-NC",[3,2,2,4],[8,24,4,1],2)]
for family,shape in [
 ("empty-N",[0,3,2,4]),("empty-C",[2,0,2,4]),
 ("empty-H",[2,3,0,4]),("empty-W",[2,3,2,0]),("empty-all",[0,0,0,0])]:
 n,c,h,w=shape
 GEOMETRIES.extend([
  (family+"-C-canonical",shape,[max(c,1)*max(h,1)*max(w,1),max(h,1)*max(w,1),max(w,1),1],2),
  (family+"-CL-raw-product",shape,[c*h*w,1,c*w,c],2),
  (family+"-CL-nonzero-product",shape,[max(c,1)*max(h,1)*max(w,1),1,max(c,1)*max(w,1),max(c,1)],2)])
FORMATS=("omitted","none",0,1,2,3)
def base_rows():
 out=[]
 for dtype,(name,width) in DTYPES.items():
  for family,shape,strides,offset in GEOMETRIES:
   for requires in ([False,True] if dtype==0 else [False]):
    span=offset+1 if 0 in shape else offset+1+sum((n-1)*s for n,s in zip(shape,strides))
    count=span+3; pattern=PATTERNS[dtype]
    raw=b"".join(pattern[i%len(pattern)].to_bytes(width,"little") for i in range(count)).hex()
    for fmt in FORMATS:
     out.append(dict(index=len(out),family=family,dtype=dtype,dtype_name=name,width=width,shape=shape,
      strides=strides,offset=offset,physical_hex=raw,memory_format=fmt,
      wire_format=0 if fmt=="omitted" else 4 if fmt=="none" else fmt,requires_grad=requires))
 return out
def digest(value):return hashlib.sha256((json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()

def rows():
 # These are the three original input byte patterns; no expected values are computed.
 return [dict(index=0,family="original-Half47-data-alias",dtype=5,dtype_name="float16",width=2,
              shape=[2],strides=[1],offset=0,physical_hex="003c0080",requires_grad=False,
              original_label="unsupported-half5-data-alias"),
         dict(index=1,family="original-Half47-data-alias",dtype=6,dtype_name="bfloat16",width=2,
              shape=[2],strides=[1],offset=0,physical_hex="803f0080",requires_grad=False,
              original_label="unsupported-half6-data-alias"),
         dict(index=2,family="original-F64-48-data-alias",dtype=4,dtype_name="float64",width=8,
              shape=[2],strides=[1],offset=0,physical_hex="000000000000f03f0000000000000080",requires_grad=False,
              original_label="unsupported-F64-data-alias")]
