"""Independent whole-file composition review, without executing Torch or native."""
import hashlib,json,re,stat
from pathlib import Path
ROOT=Path('/run/heptatorch-root-weighted-rmsprop3594-v1')
OUT=Path('/tmp/heptatorch-class-index-weighted3471-v1/review-joint3594-v1')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole regular single-link review input')
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete review input');return b
report_raw=read(ROOT/'source-v1/source-admission.json');report=json.loads(report_raw)
parents={name:read(Path(row['path'])) for name,row in report['parents'].items()}
for name,raw in parents.items():need(pin(raw)=={k:report['parents'][name][k] for k in ('bytes','sha256')},'exact complete parent '+name)
candidate=read(ROOT/'source-v1/aggregate.hepta');need(pin(candidate)==report['source'],'entire actual source output')
pattern=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
def functions(raw):
    matches=list(pattern.finditer(raw.decode()));bodies={m[1]:m[0] for m in matches};need(len(matches)==len(bodies),'all unique whole bodies');return bodies
parsed={n:functions(b) for n,b in parents.items()};cur=functions(candidate)
b,w,r=(parsed[n] for n in ('joint3471','weighted3483','rmsprop3582'))
need([len(b),len(w),len(r),len(cur)]==[3471,3483,3582,3594],'all complete source populations')
wc={n for n in b if b[n]!=w[n]};rc={n for n in b if b[n]!=r[n]}
wa={n:w[n] for n in w if n not in b};ra={n:r[n] for n in r if n not in b}
need(wc=={'classnll3410_wire','classnll3410_backward','classnll3410_backward_check'},'exact three weighted CE replacements')
need(rc=={'command','state_header','owned_optimizer_command','optimizer_audit_record'},'exact four RMSprop entry replacements')
need(len(wa)==12 and len(ra)==111 and not(wc&rc) and not(set(wa)&set(ra)),'entire independent source additions')
need(set(cur)==set(b)|set(wa)|set(ra),'complete union without omissions or extra helpers')
need(all(cur[n]==w[n] for n in wc|set(wa)),'all weighted complete bodies retained')
need(all(cur[n]==r[n] for n in rc|set(ra)),'all RMSprop complete bodies retained')
need(all(cur[n]==b[n] for n in set(b)-wc-rc),'every unaffected complete shared body retained')
def recover(text,added,changes,original):
    for n,body in added.items():need(text.count(body)==1,'unique added whole body '+n);text=text.replace(body,'',1)
    for n in changes:need(text.count(cur[n])==1,'unique whole replacement '+n);text=text.replace(cur[n],b[n],1)
    need(text.encode()==original,'entire independently recovered parent bytes');return text
recover(candidate.decode(),wa,wc,parents['rmsprop3582'])
weighted=recover(candidate.decode(),ra,rc,parents['weighted3483'])
recover(weighted,wa,wc,parents['joint3471'])
composer=read(ROOT/'repository/tools/current_runtime/weighted_rmsprop3594_v1/compose.py')
inputs={n:read(ROOT/'repository/tools/current_runtime/weighted_rmsprop3594_v1'/n) for n in report['source_inputs']}
need(all(pin(raw)==report['source_inputs'][n] for n,raw in inputs.items()),'all complete source implementation bytes')
result=dict(schema='heptatorch.weighted-rmsprop3594.independent-whole-composition-review.v1',
            status='PASS_COMPLETE_SOURCE_COMPOSITION_REVIEW',source=pin(candidate),parents={n:pin(raw) for n,raw in parents.items()},
            root_source_proof=pin(report_raw),composer=pin(composer),source_inputs={n:pin(raw) for n,raw in inputs.items()},
            functions=3594,whole_parent_inverses=['joint3471','weighted3483','rmsprop3582'],
            weighted_complete_changed=sorted(wc),weighted_complete_added={n:pin(v.encode()) for n,v in sorted(wa.items())},
            RMSprop_complete_changed=sorted(rc),RMSprop_complete_added={n:pin(v.encode()) for n,v in sorted(ra.items())},
            unaffected_complete_shared_functions=3471-len(wc)-len(rc),replacement_and_addition_sets_disjoint=True,
            current_physical_inputs_all_single_link=True,
            source_reader_note='The reviewed composer records stable st_nlink but does not itself require st_nlink == 1. All actual inputs independently read here satisfy one link; restoring the prior source gate is a separate small source-policy correction.',
            native_compilation_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
OUT.mkdir(exist_ok=False)
(OUT/'review.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
(OUT/'reviewed-compose.py').write_bytes(composer)
(OUT/'root-source-admission.json').write_bytes(report_raw)
print(json.dumps({'status':result['status'],'source':result['source'],'functions':3594,'all_three_whole_inverses':True,'unaffected':result['unaffected_complete_shared_functions']}))
