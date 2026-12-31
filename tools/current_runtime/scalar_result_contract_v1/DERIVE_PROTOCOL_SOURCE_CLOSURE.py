#!/usr/bin/env python3
"""Extract the entire fixed 16-function Scalar value call closure."""
import argparse,hashlib,json,re,stat
from pathlib import Path
PROFILE={'bytes':21792,'sha256':'547793c686ccb480b44bbe193117dc69ffa79b3581caa926819588bd8b9d6a5c'}
CORE={'bytes':15710801,'sha256':'647d8692ce816fc8dba2bb034b53ee0387850ac30bb86c25db75dabe2c270451'}
EXTENSION={'bytes':11906,'sha256':'e7ab752810e00ca0aeaa862397a42092c9cdd42e4e0c7e68fb2caa74f82c1dd0'}
CLOSURE={'bytes':19512,'sha256':'5f6bc4948c8d6c5eb25f48f48250c98f5d80084cda1ca7e40ee66676b1f51b99'}
RELATIVE_CORE='source82/tools/current_runtime/source/runtime.hepta'
PATTERN=r'^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n[\s\S]*?^end\n'
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(path,expected):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary complete source');b=path.read_bytes();z=path.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),'stable complete source');need(pin(b)==expected,'whole fixed source identity '+str(path));return b
def definitions(raw):
 matches=list(re.finditer(PATTERN,raw.decode(),re.M));need(len({m[1]for m in matches})==len(matches),'no duplicate complete functions');return {m[1]:m[0] for m in matches}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('package','extension','output'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'fresh source closure output');a.output.mkdir(parents=True)
 profile_raw=read(a.package/'PROFILE.json',PROFILE);profile=json.loads(profile_raw);need(profile['files'][RELATIVE_CORE]==CORE and profile['source_counts']=={'functions':4482,'blocks':44491,'instructions':210595,'units_planned':64} and profile['runtime_qualified'] is False,'whole candidate profile and exact core declaration')
 core=read(a.package/RELATIVE_CORE,CORE);extension=read(a.extension,EXTENSION);all_functions=definitions(core);new=definitions(extension);need(len(all_functions)==4482 and len(new)==12 and all(all_functions[n]==b for n,b in new.items()),'all source functions and exact12 new bodies')
 pending=['purescalar_value_v1'];seen=set()
 while pending:
  name=pending.pop()
  if name in seen:continue
  need(name in all_functions,'every complete transitive call target exists');seen.add(name);pending.extend(re.findall(r'"function":"(\w+)"',all_functions[name]))
 need(len(seen)==16,'complete original value closure')
 rows=[{'name':n,'whole_original_utf8':all_functions[n],**pin(all_functions[n].encode()),'calls':re.findall(r'"function":"(\w+)"',all_functions[n])}for n in sorted(seen)]
 raw=('hia-asm.v1 hepta.hia.program.v8 scalar_protocol_complete_value_closure_v1\n'+''.join(all_functions[n]for n in sorted(seen))).encode();need(pin(raw)==CLOSURE,'exact complete value closure')
 (a.output/'PURE_VALUE_CLOSURE.hepta').write_bytes(raw)
 relation={'schema':'heptatorch.scalar-result.complete-source-value-closure.v1','profile':PROFILE,'complete_core':CORE,'extension':EXTENSION,'complete_core_functions':4482,'all12_extension_bodies_byte_equal':True,'root':'purescalar_value_v1','complete_call_closure':rows,'closure':CLOSURE,'all_transitive_calls_present':True,'all16_complete_bodies_byte_identical_to_full_core':True,'native_executed':False,'runtime_qualified':False}
 (a.output/'COMPLETE_SOURCE_RELATION.json').write_text(json.dumps(relation,sort_keys=True,indent=2)+'\n')
 for path,w in ((a.package/'PROFILE.json',PROFILE),(a.package/RELATIVE_CORE,CORE),(a.extension,EXTENSION)):read(path,w)
 print(json.dumps({'status':'PASS_COMPLETE_FIXED16_VALUE_CLOSURE','closure':CLOSURE,'full_core_functions':4482,'native_executed':False},sort_keys=True))
if __name__=='__main__':main()
