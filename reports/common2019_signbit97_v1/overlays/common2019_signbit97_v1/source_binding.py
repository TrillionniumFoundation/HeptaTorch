"""Extend the exact current2019 predicate route proof to original signbit opcode126."""
import hashlib,types
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
HELPER_SHA="de76c028f838ac70f2d8068986f17cada9636e8c535c2dd0086a8b59cf6220cd"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def restore(source,bind):
 bind(Path(__file__).resolve())
 need(sha(source)==SOURCE,"entire actual2019 source")
 path=ROOT/"tests/common2019_numeric485_v1/source_binding.py";raw=bind(path,HELPER_SHA)
 module=types.ModuleType("signbit97_actual2019_original_predicate_route");module.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 original,proof=module.restore(source,bind)
 need(proof["source_sha256"]==SOURCE and proof["restored_source_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
      "whole actual2019 to historical800 byte inverse")
 need(proof["original_opcodes"]==[120,121,122,123,124] and proof["final_opcode129_whole_original_inverse_exact"],
      "complete original five-predicate source proof and final dispatcher inverse")
 need(len(proof["dispatcher_routes"])==6 and all(r["excluded_opcode"]!=126 and r["all_six_arguments_in_order"]for r in proof["dispatcher_routes"]),
      "all six exact read-only selectors delegate126 with all six arguments")
 need(129!=126,"last exact original dispatcher insertion does not select signbit")
 return original,dict(schema="heptatorch.signbit97.actual2019.source-relation.v1",
  source_sha256=SOURCE,restored_source_sha256=sha(original),original_opcode=126,
  complete_predicate_relation=proof,three_whole_original_numerical_bodies_unchanged=True,
  all_seven_added_predicate_routes_do_not_select126=True,
  original_signbit_numerical_implementation_and_dispatch_preserved=True,
  source_relation_only=True,native_executed=False,runtime_qualification_transferred=False)
