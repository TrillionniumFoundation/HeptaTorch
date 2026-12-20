"""Full desktop successor source gate with the complete original controller inverse."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m);return m
def inverse(before,after,proof,count):
    need(pin(before)==proof['basis']and pin(after)==proof['derived'],'whole inverse identities')
    current=before.decode()
    for row in proof['edits']:
        need(current.count(row['before'])==1,'one exact forward anchor')
        current=current.replace(row['before'],row['after'],1)
    need(current.encode()==after,'whole successor forward')
    for row in reversed(proof['edits']):
        need(current.count(row['after'])==1,'one exact reverse anchor')
        current=current.replace(row['after'],row['before'],1)
    need(current.encode()==before and len(proof['edits'])==count,'whole original reverse')
def check(root):
    root=Path(root);need(root.is_dir()and not root.is_symlink(),'ordinary current source root')
    basis={'run.py','basis-run.py','controller-inverse.json','source_check.py','source-lock.json'}
    own={'run.py','admission.py','source_check.py','controller-inverse.json','binding.json',
         'basis-primary-admission.py','admission-inverse.json','basis-request.json','source-lock.json'}
    names=own|{'basis/'+n for n in basis}
    need(not any(q.is_symlink()for q in root.rglob('*'))
         and {q.relative_to(root).as_posix()for q in root.rglob('*')if q.is_file()}==names,
         'closed complete14 current controller source')
    lock=json.loads((root/'source-lock.json').read_bytes())
    need({r['path']for r in lock['files']}==names-{'source-lock.json'},'exact13-member source lock')
    for row in lock['files']:
        q=root/row['path'];s=q.lstat();raw=q.read_bytes()
        need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
             and pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete source and original0644 mode')
        if q.suffix=='.py':compile(raw,str(q),'exec')
    inherited=module(root/'basis/source_check.py','old_desktop480_controller_source').check(root/'basis')
    need(inherited['status']=='PASS'and inherited['whole_forward_inverse_edits']==13
         and inherited['complete_old_helpers']==6 and inherited['original14_limits_unchanged']
         and inherited['original480_unchanged']and inherited['observer_v2_unchanged'],
         'entire original five-file thirteen-edit source gate')
    before=(root/'basis/run.py').read_bytes();after=(root/'run.py').read_bytes()
    need(pin(before)==dict(bytes=9588,sha256='c3ee5c3d6b383b9e93adcd4513948ee396788149f3427b1c23611f3af8e7073e'),
         'whole actual original desktop controller')
    inverse(before,after,json.loads((root/'controller-inverse.json').read_bytes()),14)
    primary=(root/'basis-primary-admission.py').read_bytes();admission=(root/'admission.py').read_bytes()
    need(pin(primary)==dict(bytes=11929,sha256='827db203db8ff2e775d0d3c1f5cf32770c6cea6fa59cf0db539d90cc0aa67cdb'),
         'whole previously frozen report reader')
    inverse(primary,admission,json.loads((root/'admission-inverse.json').read_bytes()),8)
    trees=[ast.parse(raw)for raw in(before,after)]
    for name in('need','pin','encode','identity','read','module','recorded_input','admit_paired'):
        nodes=[next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name)for tree in trees]
        need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),
             'whole unchanged original function '+name)
    limits=lambda t:[ast.dump(n,include_attributes=False)for n in t.body if isinstance(n,ast.Assign)
                     and any(isinstance(x,ast.Name)and x.id=='LIMITS'for x in n.targets)]
    need(limits(trees[0])==limits(trees[1]),'all original14 limits unchanged')
    mains=[next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name=='main')for t in trees]
    observation=lambda t:[ast.dump(n,include_attributes=False)for n in ast.walk(t)if isinstance(n,ast.Call)
                          and isinstance(n.func,ast.Attribute)and n.func.attr=='observe_all']
    need(observation(mains[0])==observation(mains[1])and len(observation(mains[1]))==1,'unchanged complete480 observation')
    text=after.decode()
    need("module('scan480_audit_tail_current_admission',Path(__file__).resolve().parent/'admission.py').admit(globals())"in text,
         'current complete physical reader called before native')
    need("diagnostic_only=False,public31_gate_passed=True"in text
         and "production_native_qualified=False"in text and "original35_qualified=False"in text,
         'original qualification boundaries retained')
    original_request=(root/'basis-request.json').read_bytes()
    need(pin(original_request)==dict(bytes=31756,sha256='da24a2dd093d56aad8bcf726c737ca5743b5a43816783151e39401854380d742'),
         'entire original1200 typed request retained')
    request=json.loads(original_request)
    need(request['host']=='desktop'and request['executable']=='/usr/bin/python3'
         and request['cwd']=='/tmp'and request['timeout_seconds']==1200
         and request['args'][:4]==['-I','-S','-B','-c']
         and set(request)=={'host','executable','args','cwd','timeout_seconds','idempotency_key','stdin'},
         'all original outer resource and1200 fields')
    binding=json.loads((root/'binding.json').read_bytes())
    need(binding['scope']=='DESKTOP_CURRENT_PAIRED_IMAGE'and binding['desktop9e83_status']=='UNKNOWN',
         'new image identity does not rewrite old unknown job')
    return dict(schema='scan3924.audit-tail.desktop-controller-source.layout-v2',status='PASS_SOURCE_ONLY',
        scope='DESKTOP_CURRENT_PAIRED_IMAGE',source_files=14,whole_controller_inverse_edits=14,
        whole_report_adapter_inverse_edits=8,complete_fixed31_single_function_layout_required=True,inherited_source_gate=inherited,
        complete_old_helpers=8,original14_limits_unchanged=True,deadline_seconds=1200,
        original480_observer_unchanged=True,original_fixed_reference_unchanged=True,
        current_full_physical_admission_required=True,desktop9e83_status='UNKNOWN',
        native_executed=False,reference_reexecuted=False,production_qualification_granted=False,
        basis=pin(before),derived=pin(after))
