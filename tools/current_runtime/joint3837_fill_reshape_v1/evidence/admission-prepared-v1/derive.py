#!/usr/bin/env python3
"""Whole-file successor of the complete retained800 admission, retaining its original caller."""
from pathlib import Path
import ast,hashlib,json
HERE=Path(__file__).resolve().parent
BASE=Path('/run/heptatorch-contract-ad84-v1/admission-v4')
COLD=Path('/run/heptatorch-contract-ad84-v1/joint3837-cold-preparation-v1/package')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def main():
 out=HERE/'package';out.mkdir(exist_ok=False);old=(BASE/'admission.py').read_bytes();assert pin(old)==dict(bytes=38153,sha256='19e9fdda94b88c90e520b731ca095af41b651f8c494ca2566050f1719c12c40c')
 text=old.decode();changes=[]
 def edit(before,after,count=1):
  nonlocal text
  assert text.count(before)==count,(before[:100],text.count(before));text=text.replace(before,after);changes.append(dict(before=before,after=after,count=count))
 def block(start,stop,after):
  a=text.index(start);b=text.index(stop,a);edit(text[a:b],after)
 edit('SOURCE=dict(bytes=12564779,sha256="1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0")','SOURCE=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")')
 edit('ORIGINAL_PROJECTED=dict(bytes=11416416,sha256="640663eeba7134096daf50e620e2367bbc0251678c4f81d22cab8714d4430b7e")','ORIGINAL_PROJECTED=dict(bytes=11424246,sha256="52d14ff69ab1d4a8299d34e725817eadb8dd0652c82e34b5f39416ea480bab04")')
 edit('PROJECTED=dict(bytes=11423800,sha256="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2")','PROJECTED=dict(bytes=11431630,sha256="3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899")')
 edit('7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede','ce9c7e1a07ddec2c76938a8e411bae20f69f79ef32130e3d2d674e635687bf25')
 edit('NATIVE=dict(bytes=13352960,sha256="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057")','NATIVE=dict(bytes=13361152,sha256="c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25")\nSOURCE_EVIDENCE='+repr(pin((COLD/'source_evidence.py').read_bytes()))+'\nLEGACY_BUILD_ROOT=Path("/tmp/HeptaTorch-joint3836-retain800-native-H-v1/native/build")')
 edit('SOURCE_LOCK=dict(bytes=6642,sha256="85669a995eb81f688ee532f1d162ae4d097ed92978286a71a53db399d60c95bd")','SOURCE_LOCK=dict(bytes=5904,sha256="12550ccb9bbef4db531eec58fd4ccba32768e89adbcb3fc910224ea849bcbaea")')
 line=next(l for l in text.splitlines()if l.startswith('CONTROLLERS='));controllers={p.name:pin(p.read_bytes())for p in sorted(COLD.iterdir())if p.is_file()};assert len(controllers)==11
 edit(line,'CONTROLLERS='+repr(controllers))
 edit('else source_root.parent/"package"','else source_root.parent.parent/"package"')
 old_path='source_root/"aggregate.hepta"';count=text.count(old_path);assert count==7
 edit(old_path,'source_root/"grafted/aggregate.hepta"',count)
 block(' lock=json.loads(R(source_package/"source-lock.json",SOURCE_LOCK))',' basis_record=json.loads(R(HERE/"basis-lock.json",BASIS_LOCK))',(HERE/'source-prefix.pyfrag').read_text())
 old_loop=''' for name in("build","preflight","guard"):
  whole_inverse(R(controller_root/("basis-"+name+".py")),R(controller_root/(name+".py")),json.loads(R(controller_root/(name+"-inverse.json"))))
  whole_inverse(R(controller_root/("previous-"+name+"-v1.py")),R(controller_root/(name+".py")),json.loads(R(controller_root/(name+"-v1-to-v2-inverse.json"))))
'''
 new_loop=''' need(not any(p.is_symlink()for p in controller_root.rglob("*"))and {p.relative_to(controller_root).as_posix()for p in controller_root.rglob("*")if p.is_file()}==set(CONTROLLERS),"complete11 current cold sources")
 for name in("build","guard"):
  whole_inverse(R(controller_root/("basis-retain800-"+name+".py")),R(controller_root/(name+".py")),json.loads(R(controller_root/(name+"-inverse.json"))))
 need(R(controller_root/"source_evidence.py")==R(HERE/"source_evidence.py"),"whole cold source/capacity reader preserved")
'''
 edit(old_loop,new_loop)
 edit('for name,want in outer["inputs"].items():R(Path(name),want,0o500 if Path(name)in(compiler,linker)else 0o644)','for name,want in outer["inputs"].items():R(Path(name),want,evidence["physical_inputs"][name]["mode"]if name in evidence["physical_inputs"]else (0o500 if Path(name)in(compiler,linker)else 0o644))')
 block(' known_outer_inputs={basis/r["path"]','\n partition_root=build_root/"partition"',(HERE/'outer-extension.pyfrag').read_text())
 block(' preflight_phases=[];preflight_root=preflight_path.parent',' for name in("project","partition","native-first","native-second"):',(HERE/'preflight-extension.pyfrag').read_text())
 edit('retained["candidate_functions"]==3632','retained["candidate_functions"]==3633')
 edit('summary["complete_core_bodies_matched"]==3632','summary["complete_core_bodies_matched"]==3633')
 edit('capacity["external_call_sites"]==31533','capacity["external_call_sites"]==31560')
 edit('external_call_sites=31533','external_call_sites=31560')
 edit('heptatorch.joint3836-retain800.','heptatorch.joint3837-retain800.',3)
 edit('new_native_executed=False,Torch_executed=False,new_numeric_qualification_granted=False,','complete3837_source_capacity_evidence=evidence,original_parent_admission=legacy,complete_source_capacity_evidence_pin=pin(evidence_raw),new_native_executed=False,Torch_executed=False,new_numeric_qualification_granted=False,')
 raw=text.encode();ast.parse(raw);reverse=raw
 for e in reversed(changes):
  a=e['before'].encode();b=e['after'].encode();assert reverse.count(b)==e['count'],e['before'][:100];reverse=reverse.replace(b,a)
 assert reverse==old
 before_tree=ast.parse(old);after_tree=ast.parse(raw)
 for name in ('need','pin','ident','load','explicit_functions','original_adapter_controls'):
  one=next(n for n in before_tree.body if isinstance(n,ast.FunctionDef)and n.name==name);two=next(n for n in after_tree.body if isinstance(n,ast.FunctionDef)and n.name==name);assert ast.dump(one,include_attributes=False)==ast.dump(two,include_attributes=False)
 for p in BASE.iterdir():
  if p.is_file():save(out/'basis-admission-v4'/p.name,p.read_bytes())
 save(out/'basis-lock.json',(BASE/'basis-lock.json').read_bytes());save(out/'source_evidence.py',(COLD/'source_evidence.py').read_bytes());save(out/'admission.py',raw)
 d=dict(schema='heptatorch.joint3837.complete-retained-admission-inverse.v1',original=pin(old),derived=pin(raw),changes=changes,whole_forward_inverse=True,whole_reverse_inverse=True,original_entire_parent_admission_still_executed=True,original_source_callback_and_projection_control_AST_unchanged=True,original_limits_unchanged=True,original_numeric_qualification_not_transferred=True)
 save(out/'admission-inverse.json',(json.dumps(d,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps(dict(status='PASS_COMPLETE_ADMISSION_SOURCE_FORWARD_REVERSE_ONLY',admission=pin(raw),edits=len(changes),source_files=len([p for p in out.rglob('*')if p.is_file()]),actual_native_pending_readonly_admission=True),sort_keys=True))
if __name__=='__main__':main()
