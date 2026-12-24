#!/usr/bin/env python3
"""Rebuild all 71 LayerNorm source files and all 14 client files from exact source6 bytes."""
import pathlib,sys,types,hashlib,json
P=pathlib.Path(__file__).absolute().parent
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
pos=sys.argv.index("--source-inputs-sha256");expected=sys.argv[pos+1];ib=(P/"SOURCE_INPUTS.json").read_bytes();assert hashlib.sha256(ib).hexdigest()==expected
for name,row in json.loads(ib)["files"].items():
 rel=pathlib.PurePosixPath(name);assert not rel.is_absolute()and".."not in rel.parts
 raw=(P/rel).read_bytes();assert len(raw)==row["bytes"]and hashlib.sha256(raw).hexdigest()==row["sha256"],name
m=types.ModuleType("common");m.__file__=str(P/"common.py");sys.modules["common"]=m;exec(compile((P/"common.py").read_bytes(),m.__file__,"exec"),m.__dict__)
from common import *

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("parent","output","source-inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();P,C=package(P,a.source_inputs_sha256);parent=pathlib.Path(a.parent).absolute();O=new_output(a.output,(P,parent));put(O/"PUBLIC_REQUEST.json",enc(vars(a)))
try:
 before=tree(parent/"candidate",C["parent_source67"],67);front=tree(parent/"client14",C["parent_client14"],14)
 original_pin=asset(P,C["parent_proof_asset"],O/"parent.original.json");original=read(original_pin["path"],C["parent_proof"]);proof=json.loads(original)
 reference_pin=asset(P,C["reference_asset"],O/"reference.original.json")
 assert proof["status"]=="PASS_SOURCE_ONLY"and proof["functions"]==4195 and proof["unit_count"]==49 and proof["source_count"]==67 and proof["external_calls_after"]==21866 and proof["after"]==C["parent_source67"]and proof["client_after"]==C["parent_client14"]and proof["limits"]==C["limits"]
 supplied=json.loads(read(parent/"SOURCE_PROOF.json"))
 assert supplied["after"]==proof["after"]and supplied["client_after"]==proof["client_after"]and supplied["ownership"]==proof["ownership"]and supplied["limits"]==proof["limits"]
 bound=copy.deepcopy(proof);bound["candidate"]=str(parent/"candidate");bound["client14"]=str(parent/"client14")
 undo=copy.deepcopy(bound);undo["candidate"]=proof["candidate"];undo["client14"]=proof["client14"];assert enc(undo)==original
 parentpin=put(O/"PARENT_BINDING.json",enc(bound));put(O/"PARENT_BINDING_INVERSE.json",enc(dict(original=C["parent_proof"],supplied=entry_pin(parent/"SOURCE_PROOF.json"),changed_keys=["candidate","client14"],whole_original_proof_inverse=True,source67_and_client14_byte_exact=True,original_nine_fields_are_provenance_only=True,current_physical_binding_inputs=dict(watch))))
 program=read(P/"source/GENERATE.original.py",C["source_generator"])
 q=dict(output=str(O/"generated"),program=program.decode(),parent=parentpin,composition=entry_pin(P/"composition.py"),controls=entry_pin(P/"controls/PLAN.json"),worker=entry_pin(P/"controls/WORKER.original.py"),reference=reference_pin,policy=entry_pin(P/"controls/COMPARISON_POLICY.json"),modules={n:read(P/"source/generators"/n,e).decode()for n,e in C["generator_modules"].items()},client=json.loads(read(P/"source/CLIENT_ADDITIONS.json")),previous_failure=C["preserved_failure_scope"])
 proc,receipt=child([sys.executable,"-I","-B","-S",str(P/"source/GENERATE.original.py")],O/"process",enc(q),timeout=3600);verify_receipt(receipt);S=source_state(O/"generated",C)
 for n in C["source71"]:assert pin(read(O/"generated/candidate"/n))==C["source71"][n]
 done(O,dict(schema="heptatorch.layernorm.public-reconstruction.r46.v1",status="PASS_COMPLETE_SOURCE71_CLIENT14_RECONSTRUCTION",source=entry_pin(O/"generated/SOURCE_PROOF.json"),process=receipt,parent_binding=parentpin,functions=4234,units=53,sources=71,clients=14,external_calls=22345,all16_old_whole_bodies_and39_new_bodies_bound=True,all11_copies_and4_outlines_recorded=True,complete67_parent_and14_client_inverse=True,native_executed=False,default_profile="HOLD",full_pytorch_rewrite_complete=False))
except BaseException as e:failure(O,e);raise
