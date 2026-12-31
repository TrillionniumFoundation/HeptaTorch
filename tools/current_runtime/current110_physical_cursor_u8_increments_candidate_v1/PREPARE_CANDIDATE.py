"""Prepare a minimal arithmetic-only edit of the fixed physical-cursor HIA body."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parent
PARENT=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2/CANDIDATE.hepta')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 before=PARENT.read_bytes();need(pin(before)==dict(bytes=7597,sha256='b599222415fc1b2b427db2ebf0db6eb85bcc75a67a9d2922559171ad6ca783a1')and gitsha(before)=='c7f66f983d7dde93227a0f35accf1e7139d6c195','exact published physical-cursor whole function')
 s=before.decode();steps=[]
 def edit(a,b):
  nonlocal s
  need(s.count(a)==1,'one exact arithmetic edit');old=s;at=s.index(a);s=s[:at]+b+s[at+len(a):];need(s[:at]+a+s[at+len(b):]==old,'whole immediate inverse')
  steps.append(dict(offset=len(old[:at].encode()),before=pin(old.encode()),after=pin(s.encode()),before_utf8=a,after_utf8=b))
 for tag in ('za','zv'):
  for offset in range(2,8):
   edit(f'  {tag}_offset{offset}:usize = const() {{"value":{offset}}}\n','')
   edit(f'  {tag}_index{offset}:usize = int.add.wrap({tag}_index0,{tag}_offset{offset})',f'  {tag}_index{offset}:usize = int.add.wrap({tag}_index{offset-1},{tag}_offset1)')
 edit('  sa_active:u64 = int.cast(za_fold7) {"mode":"wrap"}\n','')
 edit('  sa_zero:u64 = const() {"value":0}','  sa_zero:u8 = const() {"value":0}')
 edit('  sa_live:bool = compare.ne(sa_active,sa_zero)','  sa_live:bool = compare.ne(za_fold7,sa_zero)')
 edit('  v27:u64 = int.cast(zv_fold7) {"mode":"wrap"}\n','')
 edit('  v28:u64 = const() {"value":0}','  v28:u8 = const() {"value":0}')
 edit('  v29:bool = compare.ne(v27,v28)','  v29:bool = compare.ne(zv_fold7,v28)')
 edit('  sc_changed_tag:u64 = bit.and(sc_changed,sc_tag)\n','')
 edit('  sc_zero:u64 = const() {"value":0}\n','')
 edit('  sc_same_tag:bool = compare.eq(sc_changed_tag,sc_zero)','  sc_same_tag:bool = compare.lt(sc_changed,sc_tag)')
 after=s.encode();rev=after
 for row in reversed(steps):
  a,b=row['before_utf8'].encode(),row['after_utf8'].encode();at=row['offset'];need(pin(rev)==row['after']and rev[at:at+len(b)]==b,'whole reverse input');rev=rev[:at]+a+rev[at+len(b):];need(pin(rev)==row['before'],'whole reverse output')
 need(rev==before,'entire original physical function restored')
 effects=lambda b:[x for x in b.splitlines()if b' = buffer.load('in x or b' = buffer.store('in x]
 calls=lambda b:re.findall(rb'"function":"(\w+)"',b)
 need(effects(before)==effects(after)and calls(before)==calls(after),'all explicit ordered memory instructions and calls unchanged')
 need(before[before.index(b'block b6('):]==after[after.index(b'block b6('):],'entire original mutation suffix byte-identical')
 before_ops=len(re.findall(rb'^  [^\n]+ = ',before,re.M));after_ops=len(re.findall(rb'^  [^\n]+ = ',after,re.M))
 need(before_ops-after_ops==16,'exact sixteen pure arithmetic instructions removed')
 for tag in ('za','zv'):
  need(all((tag+'_offset'+str(i)).encode()not in after for i in range(2,8)),'all removed constants have no dangling uses')
 need(not re.search(rb'\b(sa_active|v27|sc_changed_tag|sc_zero)\b',after),'all removed temporary values have no dangling uses')
 with (ROOT/'CANDIDATE.hepta').open('xb')as f:f.write(after)
 proof=dict(schema='heptatorch.physical-cursor.u8-increments-minimal-whole-function-relation.v1',before=dict(pin(before),git_blob_sha=gitsha(before),whole_utf8=before.decode()),after=dict(pin(after),git_blob_sha=gitsha(after),whole_utf8=s),steps=steps,static_value_instructions_before=before_ops,static_value_instructions_after=after_ops,pure_arithmetic_instructions_removed=16,ordered_explicit_memory_instruction_lines_unchanged=True,all_original_calls_unchanged=True,original_mutation_suffix_byte_identical=True,identities=['For a wrapping usize value p, repeatedly adding one reaches exactly (p+k) modulo the same word width at each k from zero through seven.','For an eight-bit OR result x, x!=0 is equal to zero_extend_u64(x)!=0.','For an unsigned64 value d, (d & 2**63)==0 is equal to d<2**63.'],complete_memory_event_equivalence_qualification=None,full289_model_qualification=None,native_image_qualification=None,formal_original3043_qualification=None,wall_speedup_claimed=False)
 raw=enc(proof)
 with (ROOT/'COMPLETE_CANDIDATE_RELATION.json').open('xb')as f:f.write(raw)
 print(json.dumps(dict(status='PREPARED_ARITHMETIC_ONLY_HIA_CANDIDATE_UNQUALIFIED',candidate=pin(after),candidate_git_blob=gitsha(after),relation=pin(raw),before_instructions=before_ops,after_instructions=after_ops),sort_keys=True))
if __name__=='__main__':main()
