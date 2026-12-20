"""Create an explicit successor controller while retaining the entire original observer/pure source."""
from pathlib import Path
import ast,hashlib,importlib.util,json,os,shutil
HERE=Path(__file__).resolve().parent
F=Path('/run/heptatorch-public61ee-full480-v3')
A=Path('/run/heptatorch-public-lifecycle-v1/actual')
BASE=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4-full480-primary-v1')
P=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4-portable-v1')
PUBLIC=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1/public-lifecycle-build-v1/repository/tools/current_runtime/scan_view_integration_v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(420);assert p.read_bytes()==b
def main():
 os.umask(0o022);F.mkdir(exist_ok=False);C=F/'controller';C.mkdir();shutil.copytree(BASE/'controller',C/'basis')
 for n in('observer','pure'):shutil.copytree(BASE/n,F/n)
 reports={n:pin((A/n).read_bytes())for n in('report.json','paired-readback.json','source/source-report.json','native-first/report.json','native-second/report.json','request.json')}
 assert reports['report.json']==dict(bytes=67293,sha256='e025bdb9ff6a7ccb34cc52789cae21bf1d4369e84e7a169ce846a7f1e9fd3aee')
 assert reports['paired-readback.json']==dict(bytes=99969,sha256='16d01361b9a38f5f78162ac2785ac578ca02f3a5275cd009b1d288dde6ec76aa')
 assert reports['source/source-report.json']==dict(bytes=61287,sha256='58f237e9ebc38ffffaa268f14b05945b15600144452ad1956f29ffd63fec51a5')
 entry=json.loads((A/'report.json').read_bytes());assert entry['native']==dict(bytes=13742080,sha256='61ee5e72dd842d913c52c66713c55aad7087332fb7d53702005ec91f0f7cad03')
 reference=P/'reference-recovery-v2/scan-ad-report.json';rp=pin(reference.read_bytes());assert rp==dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2')
 binding=dict(schema='scan3940.explicit-current-successor480.binding.v1',scope='PRIMARY_PUBLIC_LIFECYCLE3940_CURRENT_PAIRED_IMAGE',root=str(F),current_pair_root=str(A),reference=str(reference),reference_pin=rp,reports=reports,profile=entry['profile'],explicit_successor_admission=True,legacy_c0_physical_qualification_transferred=False)
 save(C/'binding.json',enc(binding));save(C/'admission.py',(HERE/'admission-draft-v2.py').read_bytes());save(C/'source_check.py',(HERE/'source-check-draft.py').read_bytes());save(C/'current-pair-reader.py',(PUBLIC/'check_pair.py').read_bytes())
 before=(C/'basis/run.py').read_bytes();text=before.decode();tree=ast.parse(before);edits=[]
 values=dict(ROOT='Path('+repr(str(F))+')',IMAGE=repr(entry['native']),BUILD=repr(reports['native-first/report.json']),PROOF=repr(reports['source/source-report.json']),PAIR=repr(reports['paired-readback.json']),SECOND_BUILD=repr(reports['native-second/report.json']),SOURCE=repr(entry['full_source']),PROJECTED=repr(entry['source']),CURRENT_PAIR_ROOT='Path('+repr(str(A))+')')
 for name,value in values.items():
  node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));edits.append(dict(before=ast.get_source_segment(text,node),after=name+'='+value))
 edits.extend([dict(before="read(CURRENT_PAIR_ROOT/'native-second/build.json',SECOND_BUILD)",after="read(CURRENT_PAIR_ROOT/'native-second/report.json',SECOND_BUILD)"),dict(before="schema='scan3924.tracked-leaf.complete480.paired31.primary.v4'",after="schema='scan3940.explicit-successor.complete480.paired31.v1'"),dict(before="host_scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'",after="host_scope='PRIMARY_PUBLIC_LIFECYCLE3940_CURRENT_PAIRED_IMAGE',explicit_successor_admission=True,legacy_c0_seven_report_physical_admission_executed=False")])
 for r in edits:assert text.count(r['before'])==1;text=text.replace(r['before'],r['after'],1)
 after=text.encode();reverse=text
 for r in reversed(edits):assert reverse.count(r['after'])==1;reverse=reverse.replace(r['after'],r['before'],1)
 assert reverse.encode()==before;save(C/'run.py',after);save(C/'derivation.json',enc(dict(basis=pin(before),derived=pin(after),edits=edits,whole_inverse_equal=True,original_observation_and_limits_unchanged=True,explicit_successor_gate=True)))
 rows=[]
 for p in sorted(C.rglob('*')):
  if p.is_file():p.chmod(420);rows.append(dict(path=p.relative_to(C).as_posix(),**pin(p.read_bytes())))
 assert len(rows)==32;save(C/'source-lock.json',enc(dict(schema='scan3940.current-successor480.source-lock.v1',files=rows)))
 s=importlib.util.spec_from_file_location('prepared_public61ee_source',C/'source_check.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);result=m.check(C)
 save(F/'preparation.json',enc(dict(status='PASS_SOURCE_ONLY',source_gate=result,source_lock=pin((C/'source-lock.json').read_bytes()),binding=binding)));save(F/'prepare.py',Path(__file__).read_bytes());print(json.dumps(dict(status=result['status'],scope=binding['scope'],source_files=result['source_files'],source_lock=pin((C/'source-lock.json').read_bytes())),sort_keys=True))
if __name__=='__main__':main()
