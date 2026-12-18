"""Pure AST and whole-byte review of the immutable division observer preview."""
import ast,hashlib,json,textwrap
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-owner-div48-preview-review-r154-v1")
PRODUCER=Path("/dev/shm/heptatorch-ng6-f64div-r154-v1/source")
ARCHIVED=Path("/dev/shm/heptatorch-ng6-sub36-complete-r153-v2/restored-v1/artifacts/probe")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def function(raw,name):
 s=raw.decode();ns=[n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name==name]
 need(len(ns)==1,"one complete named function");return ast.get_source_segment(s,ns[0]).encode()
def derive(original,edits):
 s=original.decode()
 for e in edits:
  need(s.count(e["before"])==e["count"],"whole forward occurrence count")
  s=s.replace(e["before"],e["after"],e["count"])
 back=s
 for e in reversed(edits):
  need(back.count(e["after"])==e["count"],"whole inverse occurrence count")
  back=back.replace(e["after"],e["before"],e["count"])
 need(back.encode()==original,"entire original source restored");return s.encode()
def main():
 raw=(ROOT/"preview.json").read_bytes()
 need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="644f44efde46b29947104a2dae2e9bb1ccc58bf6","entire immutable original preview")
 preview=json.loads(raw);files={k:v.encode() for k,v in preview["files"].items()}
 need(preview["status"]=="SOURCE_ONLY_RUNTIME_BINDINGS_PENDING" and "runtime-config.json" not in files,"source-only preview with unfinished runtime bindings")
 syntax={n:dict(pin=pin(b),ast_nodes=sum(1 for _ in ast.walk(ast.parse(b)))) for n,b in files.items() if n.endswith(".py")}
 inv=json.loads(files["whole-source-inverses.json"]);inverses={}
 for n,row in inv["files"].items():
  before,after=files[row["basis"]],files[n]
  need(pin(before)==row["original"] and pin(after)==row["effective"] and row["complete_original_inverse"] is True,"whole pinned source relation")
  need(derive(before,row["edits"])==after,"entire effective forward source")
  inverses[n]=dict(original=pin(before),effective=pin(after),edits=len(row["edits"]),whole_inverse=True)
 need(len(inverses)==9,"all nine complete source inverses")
 archived={}
 for n,b in files.items():
  old_name=n[len("basis-sub36-"):] if n.startswith("basis-sub36-") else n;p=ARCHIVED/old_name
  if p.is_file() and (n.startswith("basis-") or n in ("model.py","derive.py")):
   actual=p.read_bytes();need(actual==b,"whole previously executed original observer "+n)
   archived[n]=dict(path=str(p),pin=pin(actual))
 engine=inv["files"]["engine.py"]
 need(engine["edits"]==[dict(before='sample["operation"]=="mul" and sample["requires_grad"][1-side]',after='sample["operation"] in ("mul","div") and sample["requires_grad"][1-side]',count=1)],"only explicit division Saved classification changes engine")
 source=(PRODUCER/"compose.py").read_bytes();basis=(PRODUCER/"basis-parent-producer.py").read_bytes()
 need(pin(source)==dict(bytes=9894,sha256="22523e95a597ff093ab4b803d0e06058bada14e86c90512b54f4655ee2e6c0b3"),"whole current producer")
 need(pin(basis)==dict(bytes=14382,sha256="0fb7d113418964e453e15ec48a3e8aa335d8f9d84236d2c9f301001b07209deb"),"whole original producer")
 helpers=("need","pin","read","write","save","functions","module","audit");utility={}
 for n in helpers:
  b,a=function(basis,n),function(source,n);need(b==a,"whole original producer utility");utility[n]=pin(b)
 bridge=files["source-bridge.py"].decode();producer=source.decode()
 start=producer.index("    new_calls=");end=producer.index("    out=a.output",start);block=textwrap.dedent(producer[start:end]).strip()
 start=bridge.index(" new_calls=");end=bridge.index(" provenance_raw=",start);inherited=textwrap.dedent(bridge[start:end]).strip()
 need(block==inherited,"entire new-helper/Saved/call-census/population predicate block is inherited")
 need(" old=original;ADDED=producer.ADDED;CHANGED=producer.CHANGED\n" in bridge,"same source maps and producer declarations")
 tree=ast.parse(bridge);tuples=[ast.literal_eval(n.iter) for n in ast.walk(tree) if isinstance(n,ast.For) and isinstance(n.iter,ast.Tuple)]
 need(helpers in tuples,"all eight original utilities checked by bridge")
 expected=ast.dump(ast.parse("producer.exact_function(basis,name)==producer.exact_function(self_raw,name)",mode="eval").body,include_attributes=False)
 need(any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="need" and n.args and ast.dump(n.args[0],include_attributes=False)==expected for n in ast.walk(tree)),"complete helper-byte comparison retained")
 original=files["basis-model105.py"];old=json.loads(files["basis-model-derivation96.json"]);sub=json.loads(files["basis-sub36-model-derivation.json"]);new=json.loads(files["model-derivation.json"])
 need(old["edits"]==sub["edits"][:-2] and sub["edits"]==new["edits"][:-3],"whole original model-prefix chain")
 models={}
 for n,row in (("original96",old),("sub36",sub),("div48",new)):
  effective=derive(original,row["edits"]);need(pin(original)==row["original"] and pin(effective)==row["effective"],"entire effective model and inverse")
  models[n]=dict(original=pin(original),effective=pin(effective),edits=len(row["edits"]))
 expected_edits=[
 dict(before='("NegBackward0","PowBackward0","MulBackward0","AddBackward0","SubBackward0")',after='("NegBackward0","PowBackward0","MulBackward0","AddBackward0","SubBackward0","DivBackward0")',count=1),
 dict(before='((0,None),(6,"NegBackward0"),(51,"PowBackward0"),(3,"MulBackward0"),(1,"AddBackward0"),(2,"SubBackward0"))',after='((0,None),(6,"NegBackward0"),(51,"PowBackward0"),(3,"MulBackward0"),(1,"AddBackward0"),(2,"SubBackward0"),(4,"DivBackward0"))',count=1),
 dict(before='(operation==3 and field in (35,36)',after='(operation in (3,4) and field in (35,36)',count=1)]
 need(new["edits"][-3:]==expected_edits,"only graph name opcode and Saved classification declarations change model")
 need((ROOT/"preview.json").read_bytes()==raw and (PRODUCER/"compose.py").read_bytes()==source and (PRODUCER/"basis-parent-producer.py").read_bytes()==basis,"entire review inputs reread")
 result=dict(status="PASS_DIV48_IMMUTABLE_SOURCE_INVERSE_AND_PRODUCER_PREDICATE_REVIEW",preview=pin(raw),preview_git_blob="644f44efde46b29947104a2dae2e9bb1ccc58bf6",complete_python_sources=syntax,whole_source_inverses=inverses,original_archived_observer_sources=archived,source_producer=pin(source),original_source_producer=pin(basis),all_eight_original_utility_bodies=utility,complete_inherited_predicate_block=block,complete_inherited_predicate_block_pin=pin(block.encode()),original_model_chain=models,only_three_division_model_declarations=expected_edits,only_engine_change=engine["edits"],full_original_version_and_layout_checks_unchanged=True,source_bridge_compose_executed_here=False,runtime_configuration_still_pending=True,call_census_alone_used_as_semantic_order_proof=False,original_native_torch_or_replay_or_observer_executed=False,actual_runtime_ABI_qualification_claimed=False,numerical_validation_or_runtime_qualification_granted=False,all_complete_inputs_reread_unchanged=True)
 data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();path=ROOT/"report.json"
 with path.open("xb") as f:f.write(data)
 need(path.read_bytes()==data,"complete review report reread")
 print(json.dumps(dict(status=result["status"],report=pin(data),python_sources=len(syntax),whole_inverses=len(inverses),archived_originals=len(archived))))
if __name__=="__main__":main()

