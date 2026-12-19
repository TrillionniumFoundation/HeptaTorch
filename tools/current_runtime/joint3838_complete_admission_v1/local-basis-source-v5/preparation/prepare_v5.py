"""Derive complete3838 reader without changing any original mathematical gate."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).resolve().parent;DRAFT=ROOT/"draft-v5"
OLD=ROOT/"basis-admission-package"
OUT=ROOT/"package-v5"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def original_segment(raw,name):
 t=ast.parse(raw);n=next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name);return ast.get_source_segment(raw,n)
files={"basis3837/"+p.relative_to(OLD).as_posix():p.read_bytes()for p in OLD.rglob("*")if p.is_file()}
assert len(files)==29
oldE=files["basis3837/source_evidence.py"].decode();oldJ=files["basis3837/admission.py"].decode()
assert pin(oldJ.encode())==dict(bytes=41767,sha256="36de226adaf5ee76c4299099d112ce4ee4bbf982d58ebdbc33b6720234756a28")
validate=original_segment(oldE,"validate_preflight");oldvalidate=validate
for before,after,count in[("==3633","==3634",1),("==31560","==31568",1),("SOURCE,3837","SOURCE,3838",1),("ORIGINAL_PROJECTION,3631","ORIGINAL_PROJECTION,3632",1),("PROJECTED,3633","PROJECTED,3634",1)]:
 assert validate.count(before)==count;(DRAFT/"preflight-original-function.py").write_text(oldvalidate+"\n");validate=validate.replace(before,after)
start=oldE.index(" projection_root=preflight.parent/'projection';");stop=oldE.index(" for path,row in list(ledger.items()):",start)if " for path,row in list(ledger.items()):"in oldE[start:]else oldE.index(" for path,want in list(ledger.items()):",start)
original_tail=oldE[start:stop];newtail=" raw=candidate\n"+original_tail
e=(DRAFT/"source-evidence-template.py").read_text().replace("__PREFLIGHT_FUNCTION__",validate).replace(" __ORIGINAL_PREFLIGHT_FULL_READBACK__\n",newtail)
e+="\n# Standalone admission is the preserved original run_admission.py.\n"
assert "__PREFLIGHT"not in e and "__ORIGINAL"not in e
ast.parse(e);files["source_evidence.py"]=e.encode()
files["original-preflight-full-readback.txt"]=original_tail.encode()
e_old_prefix=oldE[:oldE.index("def admit(")];e_old_body=oldE[oldE.index("def admit("):oldE.index("def main(")];e_old_cli=oldE[oldE.index("def main("):]
e_new_prefix=e[:e.index("def admit(")];e_new_body=e[e.index("def admit("):e.index("\n# Standalone admission")];e_new_cli=e[e.index("\n# Standalone admission"):]
e_edits=[dict(before=a,after=b,count=1)for a,b in[(e_old_prefix,e_new_prefix),(e_old_body,e_new_body),(e_old_cli,e_new_cli)]]
e_value=oldE
for row in e_edits:assert e_value.count(row["before"])==1;e_value=e_value.replace(row["before"],row["after"])
assert e_value==e
for row in reversed(e_edits):assert e_value.count(row["after"])==1;e_value=e_value.replace(row["after"],row["before"])
assert e_value==oldE
files["source-evidence-inverse.json"]=enc(dict(original=pin(oldE.encode()),derived=pin(e.encode()),changes=e_edits))
files["preflight-function-inverse.json"]=enc(dict(original=pin(oldvalidate.encode()),derived=pin(validate.encode()),changes=[dict(before=a,after=b,count=n)for a,b,n in[("==3633","==3634",1),("==31560","==31568",1),("SOURCE,3837","SOURCE,3838",1),("ORIGINAL_PROJECTION,3631","ORIGINAL_PROJECTION,3632",1),("PROJECTED,3633","PROJECTED,3634",1)]]))
value=oldJ;edits=[]
def change(before,after,count=1):
 global value
 assert value.count(before)==count,(before[:120],value.count(before),count)
 value=value.replace(before,after);edits.append(dict(before=before,after=after,count=count))
def section(start,end,after):
 i=value.index(start);j=value.index(end,i);change(value[i:j],after)
replacements={
 'SOURCE=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")':'SOURCE=dict(bytes=12576479,sha256="59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec")',
 'ORIGINAL_PROJECTED=dict(bytes=11424246,sha256="52d14ff69ab1d4a8299d34e725817eadb8dd0652c82e34b5f39416ea480bab04")':'ORIGINAL_PROJECTED=dict(bytes=11428116,sha256="91559e7eebfa014951a5babdb5d6e796a2896d26eb4cd766e8f40c800e2b5904")',
 'PROJECTED=dict(bytes=11431630,sha256="3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899")':'PROJECTED=dict(bytes=11435500,sha256="d7e537a577afff8a7f5db8cbcfaf6f0a58dd0837db45d9656b14530e625df7ee")',
 'PROJECTION_LOCK=dict(bytes=2889,sha256="ce9c7e1a07ddec2c76938a8e411bae20f69f79ef32130e3d2d674e635687bf25")':'PROJECTION_LOCK=dict(bytes=2889,sha256="8d13ac2cbea9993c80e0f601d2afb78adc29f7d22e1e6851fddf7c1c3f8c2600")',
 'NATIVE=dict(bytes=13361152,sha256="c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25")':'NATIVE=dict(bytes=13365248,sha256="616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff")'}
for a,b in replacements.items():change(a,b)
for name,new in[("SOURCE_EVIDENCE",pin(files["source_evidence.py"])),("CONTROLLERS",{p.name:pin(p.read_bytes())for p in (ROOT/"basis-native-controller").iterdir()if p.is_file()})]:
 line=next(line for line in value.splitlines()if line.startswith(name+"="));change(line,name+"="+repr(new))
section(' need(NATIVE is not None,',' basis_record=',(DRAFT/"source-block.txt").read_text())
section(' outer=json.loads(R(build_root.parent/"report.json"));receipt',' adapter_lock=',(DRAFT/"outer-block.txt").read_text())
i=value.index(' expected_outer_inputs=');j=value.index(' preflight_raw=',i);change(value[i:j],' current_input_union=set(pair["inputs"])|{str(controller_root/n)for n in CONTROLLERS}|{str(basis/r["path"])for r in basis_record["files"]}|set(evidence["physical_inputs"])\n need(current_input_union<=set(ledger),"all complete current direct producer/source/capacity inputs actually read")\n')
change('complete3837 source/readonly/retained800 controls executed','complete3838 source/readonly/retained800 controls executed')
count=value.count('source_root/"grafted/aggregate.hepta"');assert count==5,count
source_path_lines=[line for line in value.splitlines()if 'source_root/"grafted/aggregate.hepta"'in line];assert len(source_path_lines)==5
for line in source_path_lines:change(line+'\n',line.replace('source_root/"grafted/aggregate.hepta"','source_root/"joint3838/aggregate.hepta"')+'\n')
change('retained["candidate_functions"]==3633','retained["candidate_functions"]==3634')
change('capacity["external_call_sites"]==31560','capacity["external_call_sites"]==31568')
change('summary["complete_core_bodies_matched"]==3633','summary["complete_core_bodies_matched"]==3634')
change('basis_record=json.loads(R(HERE/"basis-lock.json",BASIS_LOCK))','basis_record=json.loads(R(HERE/"basis3837/basis-lock.json",BASIS_LOCK))')
line=next(line for line in value.splitlines()if line.startswith(' preflight_argv='));change(line+"\n",(DRAFT/"preflight-block.txt").read_text())
change('heptatorch.joint3837-retain800.complete-read-only-portable-native-admission.v1','heptatorch.joint3838-retain800.complete-read-only-portable-native-admission.v1')
change('external_call_sites=31560','external_call_sites=31568')
change('complete3837_source_capacity_evidence=evidence','complete3838_source_capacity_evidence=evidence')
change('original_outer_timeout_seconds=3600,all_actual_modes','original_outer_timeout_seconds=3600,actual_outer_timeout_seconds=1200,actual_outer_profile="original-phase-supervised-direct-paired-builder",all_actual_modes')
change('complete_source_capacity_evidence_pin=pin(evidence_raw)','complete_source_capacity_evidence_pin=pin(evidence_raw),source_capacity_evidence_origin="computed_by_current_pure_admission_no_prebuild_evidence_file"')
after=value
for row in reversed(edits):
 a,b=row["before"],row["after"];assert value.count(b)==row["count"],(b[:100],value.count(b),row["count"]);value=value.replace(b,a)
assert value==oldJ
ast.parse(after);files["admission.py"]=after.encode();files["admission-inverse.json"]=enc(dict(schema="heptatorch.joint3838.complete-native-admission-whole-inverse.v1",original=pin(oldJ.encode()),derived=pin(after.encode()),changes=edits,whole_forward=True,whole_reverse=True,original_parent_full_admission_still_executed=True))
files["run_admission.py"]=files["basis3837/run_admission.py"]
files["source_check.py"]=(DRAFT/"source_check.py").read_bytes()
files["source-lock.json"]=enc(dict(schema="heptatorch.joint3838.portable-admission-source.v1",files=[dict(path=n,**pin(b),mode=420)for n,b in sorted(files.items())]))
OUT.mkdir(exist_ok=False)
for name,b in files.items():
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
 if p.suffix==".py"and p.name!="original-preflight-full-readback.py":ast.parse(b)
print(json.dumps(dict(status="PREPARED_SOURCE_ONLY",files=len(files),admission=pin(files["admission.py"]),evidence=pin(files["source_evidence.py"]),source_lock=pin(files["source-lock.json"]),whole_admission_edits=len(edits)),sort_keys=True))
