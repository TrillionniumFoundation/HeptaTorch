#!/usr/bin/env python3
"""Add the unchanged original attempted-frame reader to the complete resource reader."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE/'read.py'
ORIGINAL_SHA='418c96e301bd458fb82d22e44ed97ac1d2301470f54b5c2b0022baaed93a01cf'
ATTEMPT=HERE.parent/'rankn_strided_retain_grad_v1/replay.py'
ATTEMPT_SHA='4d0f7445f9df581eb4a61c9e62986bb228fb3c2e136c4ad29098195537b16ef9'
ATTEMPT_DERIVED_SHA='94e823162cc88e24c3fae381f3555c54a62701ce6be1a8cbb2e0e6e2b06a8708'
def load(path,name,sha):
 raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('whole immutable original reader')
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(module)
 if path.read_bytes()!=raw:raise ValueError('whole reader unchanged through import')
 return module,raw
base,raw=load(ORIGINAL,'retained_resource_original_pure',ORIGINAL_SHA)
attempt,attempt_raw=load(ATTEMPT,'retained_resource_original_attempt',ATTEMPT_SHA)
attempt_source=attempt.source
if hashlib.sha256(attempt_source.encode()).hexdigest()!=ATTEMPT_DERIVED_SHA:
 raise ValueError('whole original retained native replay derivation')
classes=[n for n in ast.parse(attempt_source).body if isinstance(n,ast.ClassDef) and n.name=='Replay']
if len(classes)!=1 or [n.name for n in classes[0].body if isinstance(n,ast.FunctionDef)]!=['attempt']:
 raise ValueError('unique entire original attempted-frame class')
attempt_body=ast.get_source_segment(attempt_source,classes[0])
def with_attempt(original,native):
 namespace=dict(OriginalReplay=original,need=native.need,s=native.s)
 exec(compile(attempt_body,str(HERE/'unchanged-original-attempt.py'),'exec'),namespace)
 return namespace['Replay'],dict(source=str(ATTEMPT),whole_source_sha256=ATTEMPT_SHA,
  whole_derived_source_sha256=ATTEMPT_DERIVED_SHA,
  unchanged_complete_class=dict(bytes=len(attempt_body.encode()),sha256=hashlib.sha256(attempt_body.encode()).hexdigest()),
  all_original_request_response_owner_and_receipt_predicates_unchanged=True,
  protocol_objects_shared_with_actual_resource_driver=True)
before='    cls, inventory, derivation = make_reader(originals)\n'
after=before+'    cls, derivation["complete_original_attempt"] = with_attempt(cls, native)\n'
source=base.source
if source.count(before)!=1 or after in source:raise ValueError('unique reader class integration')
source=source.replace(before,after)
if source.count(after)!=1 or source.replace(after,before)!=base.source:
 raise ValueError('complete original resource reader inverse')
namespace=dict(__name__='retained2478_complete_resource_attempt_reader',__file__=str(ORIGINAL),
 BASIS=base.BASIS,EDIT_SPEC=base.EDIT_SPEC,DERIVATION=base.DERIVATION,with_attempt=with_attempt)
exec(compile(source,str(HERE/'derived-resource-read-v2.py'),'exec'),namespace)
def main():
 wrapper=Path(__file__).read_bytes()
 namespace['main']()
 if ORIGINAL.read_bytes()!=raw or ATTEMPT.read_bytes()!=attempt_raw or Path(__file__).read_bytes()!=wrapper:
  raise ValueError('all original and appended reader source bytes remain unchanged')
 output=Path(sys.argv[sys.argv.index('--output')+1])
 proof=dict(original_wrapper=dict(path=str(ORIGINAL),bytes=len(raw),sha256=ORIGINAL_SHA),
  original_derivation=base.DERIVATION,complete_original_resource_reader_inverse=True,
  complete_original_attempt_class_unchanged=True,extra_edit=dict(before=before,after=after,count=1),
  wrapper=dict(bytes=len(wrapper),sha256=hashlib.sha256(wrapper).hexdigest()),
  attempt_source=dict(path=str(ATTEMPT),bytes=len(attempt_raw),sha256=ATTEMPT_SHA),
  attempt_class=dict(bytes=len(attempt_body.encode()),sha256=hashlib.sha256(attempt_body.encode()).hexdigest()),
  successful_complete_reader_output=dict(path=str(output),bytes=output.stat().st_size,
      sha256=hashlib.sha256(output.read_bytes()).hexdigest()),
  native_reexecuted=False,original_numerical_and_resource_predicates_changed=False)
 with output.with_name(output.stem+'-source-inverse.json').open('x') as stream:
  json.dump(proof,stream,sort_keys=True,indent=2);stream.write('\n')
if __name__=='__main__':main()
