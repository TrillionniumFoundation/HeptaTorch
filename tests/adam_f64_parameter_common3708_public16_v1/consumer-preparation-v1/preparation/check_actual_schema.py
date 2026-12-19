#!/usr/bin/env python3
"""Check complete frozen 797d/79e6 schemas; the destination is synthetic only."""
import base64, importlib.util, json, zlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
FIXTURES = {
 'source': ('complete-source-proof-fixture.json.gz.b64',362992,'55aed8d17f20b3137214775442ed778de34f1fac33bf637bb261f551ab54fd45',2762567,'3d94a76717df350020744df96b3537cf74a11a7d739f1c51982fc1457e4b9b1d'),
 'physical': ('complete-physical-fixture.json.gz.b64',120959,'ac2ef85d35f4816ea255d996a00779f0b2d53730535952864b14732e66661715',914331,'002f9cc464ada3778568e2cebcf1cbb8e3ff4bfab68ba64a450e1c95248f9167'),
 'verifier': ('complete-verifier-fixture.json.gz.b64',354059,'19f8df391371c41f575e9586421f18e994dcce9fa33d1a52699ef69f86afdd94',2610609,'df116bfa1f22ede8007de87d3dc3d7e7d2dd4e30623c032057e6d224831b50f7')}
def module(name):
 spec=importlib.util.spec_from_file_location('f64_schema_'+name,HERE/(name+'.py'))
 result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
def run():
 R=module('complete_source_rebinding');J=module('source_binding');raw={}
 for label,(name,packed_bytes,packed_sha,raw_bytes,raw_sha) in FIXTURES.items():
  text=(HERE/name).read_bytes();packed=base64.b64decode(text.rstrip(b'\n'),validate=True)
  R.need(text==base64.b64encode(packed)+b'\n','complete canonical frozen fixture encoding')
  R.need(R.pin(packed)==dict(bytes=packed_bytes,sha256=packed_sha),'whole compressed actual fixture')
  decoder=zlib.decompressobj(31);value=decoder.decompress(packed)+decoder.flush()
  R.need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'complete gzip CRC and EOF')
  R.need(R.pin(value)==dict(bytes=raw_bytes,sha256=raw_sha),'whole actual report bytes');raw[label]=value
 source,physical=json.loads(raw['source']),json.loads(raw['physical'])
 R.need(R.encoded(source)==raw['source'] and R.encoded(physical)==raw['physical'],'entire canonical actual reports')
 before='/tmp/HeptaTorch-combined-core3708-adam-f64-source-H-v1/source';after='/synthetic-adam-f64-3708-full-actual-schema/independent-source'
 changed,paths,dependencies=R.source_transform(source,before,after)
 back,reverse_paths,reverse_dependencies=R.source_transform(changed,after,before)
 R.need(R.encoded(back)==raw['source'] and len(paths)==len(reverse_paths)==321 and len(dependencies)==len(reverse_dependencies)==32,'complete actual source schema inverse')
 changed_physical,physical_paths,physical_dependencies=R.physical_transform(physical,source,changed,before,after)
 restored,inverse_paths,inverse_dependencies=R.physical_transform(changed_physical,changed,source,after,before)
 R.need(R.encoded(restored)==raw['physical'] and len(physical_paths)==len(inverse_paths)==394 and len(physical_dependencies)==len(inverse_dependencies)==28,'complete actual physical schema inverse')
 chain=J.check_verifier(json.loads(raw['verifier']))
 R.need(chain=={'current':18,'order3700':16,'common3700':14,'Adam3695':12,'common3692':10},'all original complete verifier predicates')
 return dict(status='PASS_COMPLETE_ACTUAL3708_SCHEMAS_SYNTHETIC_INVERSE_ONLY',source=R.pin(raw['source']),physical=R.pin(raw['physical']),verifier=R.pin(raw['verifier']),source_path_changes=321,physical_path_changes=394,source_dependency_slots=32,physical_dependency_slots=28,complete_actual_verifier_chain=chain,actual_composer_reexecuted=False,physical_source_tree_reread=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))
