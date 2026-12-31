#!/usr/bin/env python3
"""Derive isolated Owner-v9/capacity controls with complete source inverses."""
import ast, copy, hashlib, json, re
from pathlib import Path

ROOT=Path(__file__).parent
BASE=ROOT/'inputs/owner-formal'
CAP=ROOT/'inputs/actual-capacity-apps'
OBS=Path('/workspace/heptatorch-precision-capacity-repaired-run-52901716347/inputs')
RESULT=ROOT/'integration-v3'
TOOLS='tools/current_runtime/'
NAME='current110_owner_capacity'
PKG=TOOLS+NAME
TEST='tests/'+NAME

def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(b)
    need(path.read_bytes()==b,'complete new control bytes')
def identity(b):return dict(**pin(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
class Edit:
    def __init__(self,name,b):
        self.name=name;self.original=b;self.value=b;self.steps=[]
    def one(self,old,new,label):
        old=old.encode() if isinstance(old,str) else old
        new=new.encode() if isinstance(new,str) else new
        need(self.value.count(old)==1,label+' unique whole preimage')
        return self.at(self.value.index(old),old,new,label)
    def at(self,at,old,new,label):
        before=self.value
        need(old!=new and before[at:at+len(old)]==old,label+' exact offset')
        after=before[:at]+new+before[at+len(old):]
        need(after[:at]+old+after[at+len(new):]==before,label+' whole reverse')
        self.steps.append(dict(label=label,offset=at,removed=old.decode(),inserted=new.decode(),before=pin(before),after=pin(after)))
        self.value=after;return self
    def all(self,old,new,label):
        old=old.encode() if isinstance(old,str) else old
        new=new.encode() if isinstance(new,str) else new
        count=self.value.count(old);need(count>0,label+' at least one exact preimage')
        for i in range(count):self.at(self.value.index(old),old,new,label+' '+str(i+1)+'/'+str(count))
        return self
    def assign(self,name,value):
        text=self.value.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text)
        nodes=[n for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name]
        need(len(nodes)==1,'one original assignment '+name);node=nodes[0]
        old=''.join(lines[node.lineno-1:node.end_lineno]).rstrip('\n')
        return self.one(old,name+' = '+repr(value),'exact '+name+' assignment')
    def finish(self,target):
        if target.endswith('.py'):ast.parse(self.value,filename=target)
        proof=dict(schema='heptatorch.owner-v9.capacity-v2.complete-control-inverse.v1',
                   original_name=self.name,target=target,
                   before=dict(**pin(self.original),whole_utf8=self.original.decode()),
                   after=dict(**pin(self.value),whole_utf8=self.value.decode()),steps=self.steps,
                   whole_forward_equal=True,whole_inverse_equal=True)
        state=self.value
        for s in reversed(self.steps):
            need(pin(state)==s['after'],'reverse source state')
            a=s['offset'];new=s['inserted'].encode();old=s['removed'].encode()
            need(state[a:a+len(new)]==new,'reverse exact removed span');state=state[:a]+old+state[a+len(new):]
            need(pin(state)==s['before'],'reverse complete input')
        need(state==self.original,'whole original reconstructed')
        put(RESULT/'install'/target,self.value)
        put(RESULT/'inverses'/(Path(target).name+'.WHOLE_INVERSE.json'),enc(proof))
        return self.value
def literal(raw,name):
    tree=ast.parse(raw)
    return ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)))
def blob(path):return path.read_bytes()
def own(name):return blob(BASE/TOOLS/name)
def cap(name):return blob(CAP/TOOLS/'current110_capacity_apps'/name)
def data_relation(before,after,name,target):
    proof=dict(schema='heptatorch.owner-v9.capacity-v2.complete-metadata-relation.v1',original_name=name,target=target,
        before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()))
    put(RESULT/'install'/target,after);put(RESULT/'inverses'/(Path(target).name+'.WHOLE_INVERSE.json'),enc(proof))
def main():
    need(not RESULT.exists(),'fresh isolated integration');RESULT.mkdir()
    profile_raw=blob(ROOT/'actual-source-v3-small/package/PROFILE.json');P=json.loads(profile_raw);pp=pin(profile_raw)
    counts=dict(functions=4470,blocks=44443,instructions=210257,external_calls=26594,unit_count=64)
    need(P['source_counts']=={k:counts[k] for k in ('functions','blocks','instructions')}|dict(units_planned=64),'genuine recomputed private source counts')
    entry_edit=Edit('Owner-v9 entry',own('current110_query_journal.py')).assign('EXPECTED_PROFILE',pp)
    entry_edit.one('parser.add_argument("--package", type=Path, default=Path(__file__).resolve().parents[2] / "runtime/current110")','parser.add_argument("--package", type=Path, required=True)','explicit private package; canonical default untouched')
    entry=entry_edit.finish(TOOLS+NAME+'.py')
    supervisor=Edit('Owner-v9 complete65',own('current110_query_journal_supervised65.py'))
    supervisor.assign('EXPECTED_ENTRY',pin(entry))
    supervisor.one('"current110_query_journal.py"','"'+NAME+'.py"','same-directory exact new entry')
    supervisor.one('dict(functions=4470,blocks=44441,instructions=210404,units_planned=64)','dict(functions=4470,blocks=44443,instructions=210257,units_planned=64)','actual combined aggregate counts')
    supervisor.one('J["instructions"]==210404 and J["blocks"]==44441','J["instructions"]==210257 and J["blocks"]==44443','actual complete build counts retain exact equality')
    supervisor=supervisor.finish(TOOLS+NAME+'_supervised65.py')
    machine=Edit('Owner-v9 complete64',own('current110_query_journal_machine64.py'))
    for n,v in [('EXPECTED_ENTRY',pin(entry)),('EXPECTED_SUPERVISOR',pin(supervisor)),('EXPECTED_PROFILE',pp),('EXPECTED_COUNTS',counts)]:machine.assign(n,v)
    machine.all('current110_query_journal.py',NAME+'.py','same directory source entry')
    machine.one('{"functions": 4470, "blocks": 44441, "instructions": 210404, "units_planned": 64}','{"functions": 4470, "blocks": 44443, "instructions": 210257, "units_planned": 64}','complete source profile count gate')
    machine=machine.finish(TOOLS+NAME+'_machine64.py')
    admission=Edit('Owner-v9 full original common admission',own('current110_query_journal/CI_ADMISSION.py'))
    admission.assign('CI_CONTROLLER_PINS',dict(cold=pin(supervisor),machine=pin(machine))).assign('CI_PROFILE_PIN',pp)
    common=literal(admission.value,'CI_FIXED_COMMON');common['counts']=counts;admission.assign('CI_FIXED_COMMON',common)
    admission.one("{'functions':4470,'blocks':44441,'instructions':210404,'units_planned':64}","{'functions':4470,'blocks':44443,'instructions':210257,'units_planned':64}",'complete current profile counts')
    admission.one("need(child['cwd']==str(Path(request['package']).parent.parent),'actual checkout working directory')",
                  "need(child['cwd']==str(Path(evidence['controller']['path']).parents[2]),'actual fixed-controller checkout working directory')",
                  'private package kept outside checkout; explicit fixed controller derives actual cwd')
    admission.one("need(nr.name=='native'and mr.name=='machine'and nr.parent==mr.parent,'same CI run input roots')",
                  "need(nr.name=='native'and mr.name=='machine'and nr.parent==mr.parent,'same CI run input roots')\n    need(package==nr.parent/'prepare/result/package','exact same-run privately composed source package')",
                  'exact private source location before actual reads')
    admission=admission.finish(PKG+'/CI_ADMISSION.py')
    factory=Edit('actual successful capacity API factory',cap('FACTORY.py'))
    ip=literal(factory.value,'INPUT_PINS');ip['CI_ADMISSION.py']=pin(admission);factory.assign('INPUT_PINS',ip)
    factory.one("cwd=lock['capacity_transition']['repository']","cwd=str(Path(actual['cold']['controller']['path']).parents[2])",'actual fixed-controller repository')
    factory=factory.finish(PKG+'/FACTORY.py')
    api=Edit('actual successful capacity API112',blob(OBS/'current110_capacity_api112.py'))
    api.assign('INPUT_PINS',ip).assign('FACTORY_PIN',pin(factory))
    api.one("package==out.parent.parent/'capacity-prepare/result/package'and out.name=='result'and out.parent.name=='capacity-api112'",
            "package==out.parent.parent/'prepare/result/package'and out.name=='result'and out.parent.name=='api112'",'private same-run API output')
    api.one("candidate_controls=repo/'tools/current_runtime/current110_capacity_apps'","candidate_controls=repo/"+repr(PKG),'new fixed common controls')
    api=api.finish(TOOLS+NAME+'_api112.py')
    frozen_old=blob(CAP/'tests/current110_capacity_apps/COPY_FIXED_FROZEN_INPUTS.json')
    cf=json.loads(frozen_old);cf['common_admission']=dict(path=PKG+'/CI_ADMISSION.py',**pin(admission));cf['canonical_entry']=dict(path=TOOLS+NAME+'.py',**pin(entry))
    frozen=enc(cf);data_relation(frozen_old,frozen,'actual complete copy/fixed inputs',TEST+'/COPY_FIXED_FROZEN_INPUTS.json')
    cp=Edit('actual successful capacity original112/208',blob(OBS/'current110_capacity_copy_fixed.py')).assign('FROZEN_IDENTITY',pin(frozen))
    cp.one('tools/current_runtime/current110_capacity_copy_fixed.py',TOOLS+NAME+'_copy_fixed.py','exact new original probe entry')
    cp.all('capacity-prepare/result/package','prepare/result/package','private composed package')
    cp.one('native_report.parent.parent.name=="capacity-native"','native_report.parent.parent.name=="native"','same-run original65 stage')
    cp.one('machine_report.parent.parent.name=="capacity-machine"','machine_report.parent.parent.name=="machine"','same-run complete64 stage')
    cp.one('O.parent.name=="capacity-"+a.family','O.parent.name==a.family','independent original family stage')
    cp.one('tests/current110_capacity_apps/COPY_FIXED_FROZEN_INPUTS.json',TEST+'/COPY_FIXED_FROZEN_INPUTS.json','complete original fixed metadata')
    cp=cp.finish(TOOLS+NAME+'_copy_fixed.py')
    bridge=Edit('actual successful capacity SGD custody',cap('CI_BRIDGE.py')).assign('ADMISSION_PIN',pin(admission))
    bridge.one("package==Path(q['source_lock']['capacity_transition']['ci_root'])/'capacity-prepare/result/package'",
               "package==Path(q['actual_lock']['cold']['outer_report']['path']).parent.parent/'prepare/result/package'",'exact private source and real cold location')
    bridge.one("Path(q['source_lock']['capacity_transition']['repository'])/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py'",
               "Path(q['actual_lock']['cold']['controller']['path']).parents[2]/'"+PKG+"/CI_ADMISSION.py'",'fixed current common module from observed controller')
    bridge=bridge.finish(PKG+'/CI_BRIDGE.py')
    worker_old=cap('SGD_RUN.py');old_bp=pin(cap('CI_BRIDGE.py'));new_bp=pin(bridge)
    oldlit=json.dumps(old_bp,separators=(',',':'));newlit=json.dumps(new_bp,separators=(',',':'))
    worker=Edit('actual successful capacity SGD worker',worker_old).one(oldlit,newlit,'complete new custody module identity').finish(PKG+'/SGD_RUN.py')
    old_inv=cap('SGD_RUN_WHOLE_INVERSE.json');wi=json.loads(old_inv);original=wi['before']['whole_utf8'].encode();state=original;steps=[]
    for s in wi['steps']:
        removed=s['removed'].encode();inserted=s['inserted'].replace(oldlit,newlit).encode()
        need(state.count(removed)==1,'original four-step SGD unique full preimage');at=state.index(removed);after=state[:at]+inserted+state[at+len(removed):]
        steps.append(dict(offset=at,removed=removed.decode(),inserted=inserted.decode(),before=pin(state),after=pin(after)));state=after
    need(state==worker and len(steps)==4,'all four original SGD source edits retained')
    wi['after']=dict(**pin(worker),whole_utf8=worker.decode());wi['steps']=steps;wi_raw=enc(wi)
    data_relation(old_inv,wi_raw,'original four-step SGD worker relation',PKG+'/SGD_RUN_WHOLE_INVERSE.json')
    sgd=Edit('actual successful capacity SGD164',blob(OBS/'current110_capacity_sgd_lifecycle.py'))
    fixed=literal(sgd.value,'FIXED');fixed.update(bridge=pin(bridge),worker=pin(worker),inverse=pin(wi_raw),admission=pin(admission))
    sgd.assign('FIXED',fixed).assign('STAGE','sgd-lifecycle')
    sgd.all('capacity-prepare/result/package','prepare/result/package','exact privately composed package')
    sgd.all('tools/current_runtime/current110_capacity_apps/',PKG+'/','whole isolated shared control paths')
    sgd=sgd.finish(TOOLS+NAME+'_sgd_lifecycle.py')
    f3043_old=blob(BASE/'tests/current110_query_journal/FROZEN_INPUTS.json');f3043=json.loads(f3043_old)
    f3043['shared_ci_admission']=dict(path=PKG+'/CI_ADMISSION.py',**pin(admission));f3043_raw=enc(f3043)
    data_relation(f3043_old,f3043_raw,'Owner-v9 complete original3043 inputs',TEST+'/ORIGINAL3043_FROZEN_INPUTS.json')
    orig=Edit('Owner-v9 original3043 complete entry',own('current110_query_journal_original3043.py')).assign('FROZEN_IDENTITY',pin(f3043_raw))
    orig.one('tests/current110_query_journal/FROZEN_INPUTS.json',TEST+'/ORIGINAL3043_FROZEN_INPUTS.json','entire original3043 input declaration')
    orig=orig.finish(TOOLS+NAME+'_original3043.py')
    # Exact source producer and its sixteen closed inputs, all unchanged.
    for n in ('FIXED_INPUTS.json','PREPARE_OWNER_CAPACITY.v2.py'):
        put(RESULT/'install'/PKG/n,blob(ROOT/n))
    for path in sorted((ROOT/'inputs/fixed').iterdir()):put(RESULT/'install'/PKG/'source_inputs'/path.name,blob(path))
    for n in ('PROFILE.json','SOURCE_INDEX.json','SOURCE_RELATION.json','PROFILE_WHOLE_RELATION.json'):
        src=ROOT/'actual-source-v3-small'/('package/PROFILE.json' if n=='PROFILE.json' else n)
        put(RESULT/'install'/PKG/('EXPECTED_'+n),blob(src))
    spec=dict(profile=pp,entry=pin(entry),supervisor=pin(supervisor),machine=pin(machine),admission=pin(admission),
              api112=pin(api),copy_fixed=pin(cp),sgd164=pin(sgd),factory=pin(factory),bridge=pin(bridge),worker=pin(worker),
              worker_inverse=pin(wi_raw),copy_fixed_inputs=pin(frozen),original3043=pin(orig),original3043_inputs=pin(f3043_raw),
              counts=counts,limits=P['original14_limits'],package_relative_to_run='prepare/result/package',
              source_constructor=pin(blob(ROOT/'PREPARE_OWNER_CAPACITY.v2.py')),source_constructor_fixed=pin(blob(ROOT/'FIXED_INPUTS.json')),
              source_index=pin(blob(ROOT/'actual-source-v3-small/SOURCE_INDEX.json')),
              source_relation=pin(blob(ROOT/'actual-source-v3-small/SOURCE_RELATION.json')),
              native_qualification=None,application_results=None,canonical_profile_modified=False)
    put(RESULT/'DERIVED_COMPONENTS.json',enc(spec))
    print(json.dumps({'status':'DERIVED_COMPLETE_SOURCE_INVERSES','files':sum(p.is_file() for p in RESULT.rglob('*')),'components':spec},sort_keys=True))
if __name__=='__main__':main()
