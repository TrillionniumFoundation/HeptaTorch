"""Exact alpha-renaming repair of the first component command draft."""
import argparse, hashlib, json, re, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import generate as prior
RUNTIME=prior.RUNTIME
PLACEMENT=prior.PLACEMENT
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def alpha(b,prefix):
 names=set(re.findall(rb'\b([A-Za-z_][A-Za-z_0-9]*):(?:u64|u32|u16|u8|usize|bool|readbuf|mutbuf)\b',b))
 mapping={n:prefix+n for n in names};assert not set(mapping.values())&set(re.findall(rb'\b[A-Za-z_][A-Za-z_0-9]*\b',b))
 out=re.sub(rb'\b[A-Za-z_][A-Za-z_0-9]*\b',lambda m:mapping.get(m[0],m[0]),b)
 inverse={v:k for k,v in mapping.items()};assert re.sub(rb'\b[A-Za-z_][A-Za-z_0-9]*\b',lambda m:inverse.get(m[0],m[0]),out)==b
 return out,{k.decode():v.decode() for k,v in sorted(mapping.items())}
def generate(runtime,helper_bodies=None):
 old,changes,added,report=prior.generate(runtime,helper_bodies);records=[]
 for name,stop,namespace in [('command',b'block fill_guard(',b'cpc_'),('complex_command_refusal_v1',b'block fill_candidate_opcode(',b'cpr_')]:
  b=changes[name].encode();at=b.index(stop);head,m=alpha(b[:at],namespace);out=head+b[at:]
  changes[name]=out.decode();report['changed'][name]['after']=pin(out)
  records.append({'function':name,'before':pin(b),'after':pin(out),'complete_suffix':pin(b[at:]),'variable_mapping':m,'whole_alpha_inverse':True})
 name='complex_component_command_v1';b=added[name].encode()
 x=b.replace(b'  result:u64 = call(cs,cn,lane)',b'  computed_result:u64 = call(cs,cn,lane)').replace(b'jump finish(co,cs,cat,cfloor,result)',b'jump finish(co,cs,cat,cfloor,computed_result)')
 assert x!=b and x.replace(b'  computed_result:u64 = call(cs,cn,lane)',b'  result:u64 = call(cs,cn,lane)').replace(b'jump finish(co,cs,cat,cfloor,computed_result)',b'jump finish(co,cs,cat,cfloor,result)')==b
 out,m=alpha(x,b'cmp_');added[name]=out.decode();report['added'][name]=pin(out)
 records.append({'function':name,'before':pin(b),'after':pin(out),'variable_mapping':m,'compute_block_result_renamed':'computed_result','whole_alpha_inverse':True})
 report['alpha_repair']=records;report['schema']='heptatorch.complex-components.delta.v2'
 return old,changes,added,report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--runtime',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 old,ch,ad,rep=generate(a.runtime.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
 for label,rows in [('before',{n:old[n] for n in ch}),('after',{n:b.encode() for n,b in ch.items()}),('added',{n:b.encode() for n,b in ad.items()})]:
  (a.output/label).mkdir()
  for n,b in rows.items():
   with (a.output/label/(n+'.hepta')).open('xb')as f:assert f.write(b)==len(b)
 (a.output/'helper-derivation.json').write_bytes(enc(rep));print(json.dumps(rep,sort_keys=True))
if __name__=='__main__':main()
