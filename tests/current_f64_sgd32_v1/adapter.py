"""Whole original32 controller and pure driver derivations; all cases unchanged."""
import ast,types
import common
from pathlib import Path

def controller(complete_paired):
 path=common.ORIGINAL/"run32.py";raw=common.read(path)
 common.need(common.pin(raw)==dict(bytes=10844,sha256="d6862c38f89037640a1ae00d15299ea954fa288d43ebcf6f97b8abead3189cd0"),"entire original32 controller")
 text=raw.decode()
 start=text.index("def build_admit(paired):")
 end=text.index("\ndef main():",start)
 before=text[start:end]
 after="def build_admit(paired):\n return CURRENT_COMPLETE_PAIRED(paired)\n"
 edits=[
  ("SOURCE='957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342'","SOURCE='"+common.SOURCE+"'",1),
  ("IMAGE='e65ff30adedb248158b15a8d89f07d5ce0e8645befd93fc2c2e7eec170e54e85'","IMAGE='"+common.IMAGE+"'",1),
  (before,after,1),
  ("COMMON3128","CURRENT3147",text.count("COMMON3128"))]
 source,proof=common.apply(raw,edits,"complete original32 controller candidate-only admission")
 # Every other function and the full main body preserve the old predicates.
 old={n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 new={n.name:ast.get_source_segment(source,n) for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 common.need(set(old)==set(new) and all(new[k]==old[k] for k in old if k not in ("build_admit","main")),"all original source and wire readers unchanged")
 common.need(new["main"].replace("CURRENT3147","COMMON3128")==old["main"],"whole original32 main only changes candidate result labels")
 module=types.ModuleType("current3147_complete_original32_controller");module.__file__=str(path);module.CURRENT_COMPLETE_PAIRED=complete_paired
 exec(compile(source,str(path)+":whole-current3147-admission","exec",dont_inherit=True,optimize=0),module.__dict__)
 return module,proof,source

def pure_driver(installer):
 path=common.ORIGINAL/"repository/tests/typed_training_optimizer_application_v1/run.py"
 raw=common.read(path);common.need(common.pin(raw)==dict(bytes=16520,sha256="1103b0c9c4bf4cd2cbb7765c98553f2dd62f54f5ae08b98988def5c5a286267e"),"entire original32 application")
 old='    selected = set(range(len(cases))) if not args.indices else {int(x) for x in args.indices.split(",")}\n'
 new='    _CURRENT_REPLAY_INSTALL(modules, args)\n'+old
 source,proof=common.apply(raw,[
  (old,new,1),
  ('schema="heptatorch.f64-sgd-application.native.v1"','schema="heptatorch.f64-sgd-application.complete-raw-replay.v1"',1),
  ('native_executed=True, Torch_executed=False','native_executed=False, Torch_executed=False',1)],
  "whole original32 driver raw replay transport and truthful execution metadata")
 original_functions={n.name:ast.get_source_segment(raw.decode(),n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
 current_functions={n.name:ast.get_source_segment(source,n) for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
 common.need(set(current_functions)==set(original_functions) and all(current_functions[k]==original_functions[k] for k in original_functions if k!="native"),"entire original population/reference/native_case/main unchanged")
 module=types.ModuleType("current3147_complete_original32_pure");module.__file__=str(path);module._CURRENT_REPLAY_INSTALL=installer
 exec(compile(source,str(path)+":complete-raw-replay","exec",dont_inherit=True,optimize=0),module.__dict__)
 return module,proof,source
