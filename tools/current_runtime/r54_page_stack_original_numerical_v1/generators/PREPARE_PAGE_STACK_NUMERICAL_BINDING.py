"""Freeze the explicit build-verifier adaptation without inventing an image.

All original731/additional1068 comparator, protocol, resource, reader and
reference producer bytes remain unchanged from the actually executed v2 route.
"""
import ast,hashlib,json,types
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
P=Path('/tmp/heptatorch-page-stack-numerical-binding-template-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 need(not P.exists(),'fresh local numerical binding template')
 base=(W/'native-original/current_build.original.py').read_bytes()
 need(pin(base)=={'bytes': 5128, 'sha256': '870424825a7c1c6537488729f6f1130dd3dbd9de3733ec6e6997603b3df17c26'},'whole original current cold binding')
 body=(W/'PAGE_STACK_NUMERICAL_COLD_BODY.py').read_bytes();ast.parse(body)
 current=base;steps=[]
 def edit(old,new,label):
  nonlocal current
  old=old.encode();new=new.encode();need(current.count(old)==1,'one explicit complete source edit '+label);at=current.index(old);after=current[:at]+new+current[at+len(old):]
  steps.append(dict(label=label,offset=at,before=pin(current),after=pin(after),removed=old.decode(),inserted=new.decode()));current=after
 edit('Only the original generic build verifier is called.  Its unrelated R53 suite\nqualification is not claimed.  A native pin must come from a new actual build;\nthe candidate never inherits the old image\'s qualification.',
      'The original generic verifier is retained in full.  A separate, explicitly\nproved derivative binds only the actual execution-source and tool paths.\nThe new image requires its own actual build and gains no R53 suite qualification.',
      'describe the explicit whole-verifier derivation without inherited qualification')
 edit('    class CurrentBuild:\n',
      '    page_stack_module = strict.module(controls / "PAGE_STACK_BUILD_BINDING.py", "smallint_explicit_page_stack_build_binding")\n'
      '    page_stack = page_stack_module.prepare(strict, repository, controls, expected, request, supervised, verifier, frozen, frozen_raw)\n\n'
      '    class CurrentBuild:\n','explicit complete tool/builder/image authority before native qualification')
 edit('            value = verifier.build(candidate, Path(request["source_index"]["path"]),',
      '            value = page_stack["build"](candidate, Path(request["source_index"]["path"]),',
      'separately derived full original verifier with exact physical mapping')
 edit('request["native"]["sha256"], Path(request["build_report"]["path"]), frozen)',
      'request["native"]["sha256"], Path(request["build_report"]["path"]), page_stack["frozen"])',
      'one explicitly proved current linker identity; complete original frozen document retained')
 edit('            return dict(value, actual_supervised_original65=request["supervised_report"])',
      '            page_stack["final_read"]()\n'
      '            return dict(value, actual_supervised_original65=request["supervised_report"],\n'
      '                        complete_executed_toolchain_relation=page_stack["relation"])',
      'whole new authority inputs reread and complete explicit relation preserved')
 ast.parse(current);reverse=current
 for row in reversed(steps):
  a,b=row['removed'].encode(),row['inserted'].encode();at=row['offset'];need(pin(reverse)==row['after']and reverse[at:at+len(b)]==b,'whole reverse binding step');reverse=reverse[:at]+a+reverse[at+len(b):];need(pin(reverse)==row['before'],'whole original binding step')
 need(reverse==base,'entire prior current_build recovered')
 inverse=dict(schema='r54.page-stack.numeric-current-build-whole-inverse.v1',before=dict(**pin(base),whole_utf8=base.decode()),after=dict(**pin(current),whole_utf8=current.decode()),steps=steps,original_numerical_populations_unchanged=True)
 P.mkdir()
 files={'ORIGINAL_CURRENT_BUILD.py':base,'current_build.py':current,'PAGE_STACK_BUILD_BINDING.py':body,'CURRENT_BUILD_WHOLE_INVERSE.json':enc(inverse),'ORIGINAL_GENERIC_VERIFY.py':(W.parent/'r54-smallint-classify-v1/original-repo/tests/integrated_compat_r53_v1/verify.py').read_bytes(),'ORIGINAL_GENERIC_FROZEN.json':(W.parent/'r54-smallint-classify-v1/original-repo/tests/integrated_compat_r53_v1/FROZEN_INPUTS.json').read_bytes()}
 for n,b in files.items():
  with(P/n).open('xb')as f:f.write(b)
  need((P/n).read_bytes()==b,'complete source checkpoint')
 report=dict(schema='r54.page-stack.numerical-binding-template.v1',status='PREPARED_EXPLICIT_BUILD_MAPPING_UNBOUND',outputs={n:pin(b)for n,b in files.items()},current_build_edits=len(steps),full_original_generic_verifier_preserved=True,original_case_count=731,original_calls=2193,additional_case_count=1068,additional_calls=3204,original_per_frame_timeout_seconds=120,original_resource_case_bytes=24<<20,original_native_outer_seconds=1200,original_native_memory_max_bytes=4<<30,native=None,machine=None,numerical_qualification=None)
 (P/'TEMPLATE_REPORT.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
