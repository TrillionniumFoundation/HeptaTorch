"""Extract unchanged original C10 join into a pure callable; retain full inverse."""
import argparse,hashlib,json
from pathlib import Path
PIN={'bytes':15364,'sha256':'8446ff897bb237612ace5634f2259c8c5d3429e3e773df7a54bbe847cbf47ec6'}
def identity(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();raw=a.source.read_bytes();assert identity(raw)==PIN;source=raw.decode()
 hs=source.index('def actual_scalar_type(q):\n');he=source.index('def main():\n',hs);helpers=source[hs:he]
 es=source.index("block=enum.split('#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)')");ee=source.index(' trace=json.loads(',es);enum_header=source[es:ee]
 bs=source.index(' join=[];counts=collections.Counter()\n');be=source.index(" dump(out/'COMPLETE_JOIN.json',join)\n",bs);body=source[bs:be]
 prefix='import collections,re\nfrom common import need\n';header='def original_complete_C10_join(n,cases,oracle,cpp,enum):\n ';suffix=' return join,dict(counts)\n'
 new=(prefix+helpers+header+enum_header+body+suffix).encode();compile(new,'ORIGINAL_COMPLETE_C10_JOIN.py','exec');a.output.mkdir(parents=True,exist_ok=True)
 target=a.output/'ORIGINAL_COMPLETE_C10_JOIN.py';assert not target.exists();target.write_bytes(new)
 relation={'schema':'heptatorch.scalar-result.original-complete-C10-join-extraction.v1','before':{'pin':PIN,'whole_utf8':source},'after':{'pin':identity(new),'whole_utf8':new.decode()},'ranges':{'helpers':[hs,he],'enum_header':[es,ee],'complete_join':[bs,be]},'added_prefix':prefix,'added_function_header':header,'added_return':suffix,'every_extracted_source_byte_unchanged':True,'original_main_executed':False}
 (a.output/'ORIGINAL_COMPLETE_C10_JOIN_INVERSE.json').write_text(json.dumps(relation,indent=2,sort_keys=True)+'\n');assert target.read_bytes()==new
 print(json.dumps({'source':PIN,'derived':identity(new),'original_source_loop_changed':False}))
if __name__=='__main__':main()
