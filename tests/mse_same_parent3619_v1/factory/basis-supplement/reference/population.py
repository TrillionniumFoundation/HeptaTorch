"""Literal same-object MSE cases; no reference values are calculated here."""
import itertools,json,math,struct

FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex")
POLICY=dict(exact_metadata=True,exact_nan_bits=True,exact_infinity_bits=True,exact_zero_bits=True,finite_absolute_tolerance=1e-6,finite_relative_tolerance=1e-5)
LAYOUTS=(
 ("scalar",[],[],0,1),
 ("vector9",[9],[1],0,9),
 ("contiguous_matrix",[2,3],[3,1],0,6),
 ("transpose",[3,2],[1,3],0,6),
 ("offset_holes",[2,3],[8,2],1,16),
)
FAMILIES={
 "finite":(0x3fa00000,0xc0200000,0x00000001,0x80000001,0x00800000,0x7f7fffff,0xbf000000,0x3e800000,0x4b000001),
 "signed_zero":(0x00000000,0x80000000,0x80000000,0x00000000),
 "quiet_nan":(0xffc23456,0x7fc12345,0x3f800000,0xbf800000,0x7fc54321,0xffc76543),
 "signaling_inf":(0x7f812345,0xff823456,0x7f800000,0xff800000,0x3f000000,0xbf000000,0x00000001,0x80000001,0x7fa34567),
}

def need(v,m):
 if not v:raise ValueError(m)
def words_hex(words):return b"".join(struct.pack("<I",w) for w in words).hex()
def positions(shape,strides,offset):
 return [offset+sum(i*s for i,s in zip(index,strides,strict=True)) for index in itertools.product(*(range(n) for n in shape))]
def description(shape,strides,offset,storage,words):
 at=positions(shape,strides,offset);need(len(at)==math.prod(shape) and len(set(at))==len(at),"non-overlapping declared geometry")
 need(all(0<=i<storage for i in at) and len(words)==len(at),"entire logical storage extent")
 backing=[0x42a50000]*storage
 for i,w in zip(at,words,strict=True):backing[i]=w
 return dict(dtype=0,shape=shape,strides=strides,storage_offset=offset,storage_elements=storage,storage_hex=words_hex(backing),raw_hex=words_hex(words),requires=True)
def seed(shape,family,reduction):
 patterns=(0x3f800000,0xbf800000,0x00000000,0x80000000,0x3f000000,0xbf000000)
 if reduction:patterns=(0x80000000,) if family=="signed_zero" else ((0xbf800000,) if reduction==2 else (0x3f800000,))
 return dict(dtype=0,shape=shape,raw_hex=words_hex([patterns[i%len(patterns)] for i in range(math.prod(shape))]),requires=False)
def make_cases():
 cases=[]
 for layout,shape,strides,offset,storage in LAYOUTS:
  for family,pattern in FAMILIES.items():
   spec=description(list(shape),list(strides),offset,storage,[pattern[i%len(pattern)] for i in range(math.prod(shape))])
   for reduction in range(3):
    cases.append(dict(name=f"same_parent_{layout}_{family}_r{reduction}",layout=layout,payload_family=family,same_parent=True,
      input=spec,target=dict(spec),reduction=reduction,seed=seed(list(shape) if reduction==0 else [],family,reduction),
      cycles=[dict(index=0,retain_graph=True),dict(index=1,retain_graph=False)],expected_cycles=2,expected_snapshot_count=12,expected_native_frames=42))
 empty=description([0,3],[3,1],0,0,[])
 for reduction in range(3):
  cases.append(dict(name=f"same_parent_empty_r{reduction}",layout="empty",payload_family="empty",same_parent=True,
    input=empty,target=dict(empty),reduction=reduction,seed=seed([0,3] if reduction==0 else [],"empty",reduction),
    cycles=[dict(index=0,retain_graph=True),dict(index=1,retain_graph=False)],expected_cycles=2,expected_snapshot_count=12,expected_native_frames=42))
 plan=dict(schema="heptatorch.mse-same-parent.public63-cases.v1",cases=cases,expected_case_count=63,expected_cycle_count=126,
   expected_snapshot_count=756,expected_native_frame_count=2646,public_tensor_fields=list(FIELDS),comparison_policy=POLICY,
   sharing="one actual Tensor/public handle used as both MSE arguments",old192_population_unchanged=True)
 validate(plan);return plan
def validate(plan):
 need(plan["expected_case_count"]==len(plan["cases"])==63 and len({c["name"] for c in plan["cases"]})==63,"entire distinct supplemental population")
 need(plan["comparison_policy"]==POLICY and plan["public_tensor_fields"]==list(FIELDS),"unchanged twelve fields and exceptional-bit policy")
 need(plan["expected_cycle_count"]==sum(len(c["cycles"]) for c in plan["cases"])==126,"all first/repeated backward cycles")
 need(plan["expected_snapshot_count"]==sum(c["expected_snapshot_count"] for c in plan["cases"])==756,"all complete snapshots")
 need(plan["expected_native_frame_count"]==sum(c["expected_native_frames"] for c in plan["cases"])==2646,"all declared public traffic")
 seen=set()
 for c in plan["cases"]:
  need(c["same_parent"] is True and c["input"]==c["target"] and c["input"]["requires"] is True,"same-parent roles both require gradients")
  need(c["reduction"] in (0,1,2) and c["cycles"]==[dict(index=0,retain_graph=True),dict(index=1,retain_graph=False)],"unmodified complete repeated-backward policy")
  need(c["expected_cycles"]==2 and c["expected_snapshot_count"]==12 and c["expected_native_frames"]==42,"per-case complete population")
  x=c["input"];shape=x["shape"];strides=x["strides"];offset=x["storage_offset"];storage=x["storage_elements"]
  need(x["dtype"]==0 and len(shape)==len(strides)<=4 and all(type(v) is int and v>=0 for v in shape+strides+[offset,storage]),"literal F32 public geometry")
  at=positions(shape,strides,offset);raw=bytes.fromhex(x["storage_hex"])
  need(len(raw)==4*storage and len(at)==math.prod(shape) and len(set(at))==len(at) and all(i<storage for i in at),"entire non-overlapping backing")
  need(b"".join(raw[4*i:4*i+4] for i in at).hex()==x["raw_hex"],"complete logical words correspond to physical fixture")
  s=c["seed"];need(s["dtype"]==0 and s["requires"] is False and s["shape"]==(shape if c["reduction"]==0 else []) and len(bytes.fromhex(s["raw_hex"]))==4*math.prod(s["shape"]),"full ordinary explicit seed")
  key=(c["layout"],c["payload_family"],c["reduction"]);need(key not in seen,"no repeated supplemental case");seen.add(key)
 need(seen=={(name,f,r) for name,*_ in LAYOUTS for f in FAMILIES for r in range(3)}|{("empty","empty",r) for r in range(3)},"complete layout/payload/reduction cross product")
 return dict(cases=63,cycles=126,snapshots=756,fields=9072,frames=2646,shared_parent_cases=63)
if __name__=="__main__":print(json.dumps(make_cases(),indent=2,allow_nan=False)+"\n",end="")
