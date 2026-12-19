#!/usr/bin/env python3
"""Run the complete frozen grammar/SSA/call-DAG gate on the new whole source."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
EXPECTED={
 'basis-build-portable.py':(18770,'46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'),
 'basis-source-checker.py':(9493,'9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'),
 'basis-ssa-slot-checker.py':(3762,'512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7'),
 'basis-joint-compose.py':(15823,'c7a6bd1987cbe86df4c37e7ce496498f7b72c960b1ced9cf8e8702fb493f6375')}
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('parent','candidate','checkers','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();D=module(HERE/'derive.py','growth_source_derivation')
 parent=a.parent.read_bytes();candidate=a.candidate.read_bytes();derived,_,_=D.derive(parent);assert candidate==derived
 loaded={}
 for name,want in EXPECTED.items():
  raw=(a.checkers/name).read_bytes();assert (len(raw),hashlib.sha256(raw).hexdigest())==want
  loaded[name]=module(a.checkers/name,'growth_'+name.replace('.','_').replace('-','_'))
 J=loaded['basis-joint-compose.py'];math=J.checked_math(candidate,loaded['basis-build-portable.py'],loaded['basis-source-checker.py'],loaded['basis-ssa-slot-checker.py'])
 assert math['functions']==3845 and math['highest_ssa_slot']<=2047 and J.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 report=dict(status='PASS_COMPLETE_WHOLE_SOURCE_ONLY',parent=D.PARENT,source=D.pin(candidate),math=math,audit=J.AUDIT,
  original_checkers={n:dict(bytes=w[0],sha256=w[1])for n,w in EXPECTED.items()},whole_parent_inverse=True,native_executed=False,Torch_executed=False)
 D.save(a.output,D.encode(report));assert a.parent.read_bytes()==parent and a.candidate.read_bytes()==candidate
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
