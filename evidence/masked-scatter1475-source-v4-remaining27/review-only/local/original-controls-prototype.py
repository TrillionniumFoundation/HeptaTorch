"""Complete canonical-byte and failure controls for bounded SOURCE evidence only."""
from pathlib import Path
import hashlib,json,stat,types

def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def original(value):
 return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load_fresh(raw,path,root,label):
 module=types.ModuleType(label);module.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 root.mkdir()
 module.configure(root,{})
 return module
def failure(fn):
 try:fn()
 except Exception as e:return dict(type=type(e).__name__,message=str(e))
 raise AssertionError("required failure did not occur")
def run(raw,source_path,out):
 out=Path(out);out.mkdir();source_path=Path(source_path)
 rows=[];negatives=[];mutants=[]
 values=[
  None,False,True,0,-1,2**300,-2**300,-0.0,0.0,1.5,5e-324,1.7976931348623157e308,
  "",'quote" slash\\ newline\n tab\t return\r nul\0',
  "中文🙂\ud800\udfff",{},[],{"z":1,"a":[None,True,{"\uffff":"e\u0301","\u00e9":"\U00010000"}]},
  {3:"three",-1:"minus",0:"zero"},{False:"false",True:"true"},
  ["dict",[[["str","z"],["list",[["int",3],["bytes","00ff"]]]],[["str","a"],["tuple",[["str","\n"]]]]]],
  {"rows":[{"ordinal":i,"definitions":["set",[["str","x"],["str","y"]]],"whole":True}for i in range(9)]},
 ]
 for n in(65535,65536,65537,196615):
  values.append({"end":"\n","data":"x"*n,"start":"é🙂"})
 nested={"leaf":3}
 for _ in range(25):nested=[nested]
 values.append(nested)
 for i,value in enumerate(values):
  io=load_fresh(raw,source_path,out/("positive-%03d"%i),"bounded_positive_%d"%i)
  target=io.ROOT/"value.json";expected=original(value)
  io.dump(target,value);actual=target.read_bytes()
  need(actual==expected and stat.S_IMODE(target.lstat().st_mode)==0o644,"all original canonical bytes/mode")
  copy=io.ROOT/"copy.json";frozen=io.copy_report(copy,target)
  need(copy.read_bytes()==expected,"complete duplicate report bytes")
  mixed={"z":False,"original":frozen,"empty":{},"a":[-0.0,"é\n"]}
  parent=io.ROOT/"parent.json";io.dump_object(parent,mixed)
  full={"z":False,"original":value,"empty":{},"a":[-0.0,"é\n"]}
  need(parent.read_bytes()==original(full),"complete canonical parent report embedding")
  need(io.COUNTS["maximum_buffer_bytes"]<=65536 and io.digest(target)==sha(expected),"bounded byte buffers and complete file hash")
  rows.append(dict(index=i,bytes=len(expected),sha256=sha(expected),copy_sha256=sha(copy.read_bytes()),parent_bytes=parent.stat().st_size,parent_sha256=sha(parent.read_bytes()),maximum_buffer_bytes=io.COUNTS["maximum_buffer_bytes"]))
 invalid=[float("nan"),float("inf"),float("-inf"),{"nested":[float("nan")]},b"bytes",{1,2},object(),{object():"bad"},{1:"one","x":"str"}]
 cycle=[];cycle.append(cycle);invalid.append(cycle)
 cycle_dict={};cycle_dict["self"]=cycle_dict;invalid.append(cycle_dict)
 for i,value in enumerate(invalid):
  io=load_fresh(raw,source_path,out/("invalid-%03d"%i),"bounded_invalid_%d"%i)
  target=io.ROOT/"must-not-exist.json"
  old=failure(lambda:original(value));new=failure(lambda:io.dump(target,value))
  need(new==old and not target.exists(),"same original encoding refusal before target creation")
  negatives.append(dict(name="invalid-json-%d"%i,original=old,actual=new,destination_absent=True))
 for name,change in [
  ("digest",lambda row:{**row,"sha256":"0"*64}),
  ("length",lambda row:{**row,"bytes":row["bytes"]+1}),
  ("mode",lambda row:{**row,"mode":0o600}),
 ]:
  io=load_fresh(raw,source_path,out/("bad-pin-"+name),"bounded_bad_pin_"+name)
  source=io.ROOT/"source.json";io.dump(source,{"original":[1,2,3]})
  exact=io.frozen(source);bad=io.FrozenJSON(source,change(exact.row))
  target=io.ROOT/"must-not-exist.json"
  got=failure(lambda:io.dump_object(target,{"report":bad}))
  need(not target.exists(),"frozen whole identity rejected before output")
  negatives.append(dict(name="frozen-"+name,error=got,destination_absent=True))
 for name,change in [
  ("changed-byte",lambda b:b.replace(b"true",b"null",1)),
  ("truncated",lambda b:b[:-1]),
  ("extra-byte",lambda b:b+b"x"),
 ]:
  io=load_fresh(raw,source_path,out/("bad-file-"+name),"bounded_bad_file_"+name)
  source=io.ROOT/"source.json";io.dump(source,{"original":True})
  exact=io.frozen(source);before=source.read_bytes();after=change(before)
  need(after!=before,"actual negative file mutation");source.write_bytes(after)
  target=io.ROOT/"must-not-exist.json"
  got=failure(lambda:io.dump_object(target,{"report":exact}))
  need(not target.exists(),"changed original report rejected")
  negatives.append(dict(name="file-"+name,error=got,whole_before_hex=before.hex(),whole_after_hex=after.hex(),destination_absent=True))
 io=load_fresh(raw,source_path,out/"existing","bounded_existing")
 target=io.ROOT/"existing.json";target.write_bytes(b"EXISTING\n");saved=target.read_bytes()
 got=failure(lambda:io.dump(target,{"value":"must not overwrite"}))
 need(got["type"]=="FileExistsError"and target.read_bytes()==saved,"create-only original file preserved")
 negatives.append(dict(name="existing-destination",error=got,unchanged=True))
 io=load_fresh(raw,source_path,out/"stream-drift","bounded_drift")
 target=io.ROOT/"drift.json";calls=[0]
 def changing():
  calls[0]+=1
  yield b'{"value":1}\n'if calls[0]==1 else b'{"value":2}\n'
 got=failure(lambda:io._publish(target,changing))
 need(str(target)not in io.WRITTEN and got["type"]=="AssertionError","stream drift never becomes a verified report")
 negatives.append(dict(name="preflight-write-drift",error=got,verified=False,actual_hex=target.read_bytes().hex()))
 mutations=[
  ("unsorted-keys",'json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False)','json.JSONEncoder(sort_keys=False,indent=2,allow_nan=False)',"value"),
  ("different-indent",'json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False)','json.JSONEncoder(sort_keys=True,indent=4,allow_nan=False)',"value"),
  ("missing-final-LF",'if newline:yield b"\\n"','if newline:yield b""',"value"),
  ("lost-field-dictionary",'for token in encoder.iterencode(value):','for token in encoder.iterencode({}if type(value)is dict else value):',"value"),
  ("unindented-parent-fragment",'yield part.replace(b"\\n",b"\\n  ")','yield part',"parent"),
 ]
 text=raw.decode()
 for i,(name,before,after,kind)in enumerate(mutations):
  need(text.count(before)==1 and text.count(after)==0,"one complete helper mutation")
  changed=text.replace(before,after,1)
  need(changed.count(after)==1 and changed.replace(after,before,1)==text,"whole helper inverse")
  mutant_raw=changed.encode();root=out/("mutant-%02d-%s"%(i,name))
  io=load_fresh(mutant_raw,source_path,root,"bounded_mutant_%d"%i)
  value={"z":[1,{"b":2,"a":3}],"a":"é\n"}
  source=root/"source.json";io.dump(source,value)
  if kind=="value":detected=source.read_bytes()!=original(value)
  else:
   parent=root/"parent.json";io.dump_object(parent,{"p":io.frozen(source),"a":0})
   detected=parent.read_bytes()!=original({"p":value,"a":0})
  need(detected,"whole canonical comparison detects actual helper mutant")
  (root/"complete-mutant.py").write_bytes(mutant_raw)
  mutants.append(dict(name=name,complete_before_sha256=sha(raw),complete_after_sha256=sha(mutant_raw),before=before,after=after,complete_inverse=True,actual_byte_difference=True))
 report=dict(schema="heptatorch.bounded-source-evidence-controls.v1",status="PASS_BOUNDED_CANONICAL_IO_CONTROLS_ONLY",helper_bytes=len(raw),helper_sha256=sha(raw),positive_cases=len(rows),refused_cases=len(negatives),semantic_serialization_mutants=len(mutants),positives=rows,refusals=negatives,mutants=mutants,all_original_json_options=True,all_original_fields_and_terminal_LF_preserved=True,whole_parent_fragment_bytes_preserved=True,HIA_interpreted=False,compiler_executed=False,native_executed=False,reference_executed=False)
 (out/"report.json").write_bytes(original(report))
 return report
