"""Independently verify the fixed readonly package before remote execution."""
import ast,base64,hashlib,json,zlib
from pathlib import Path
P=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/smallint-readonly-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k] for k in ('bytes','sha256')}
def need(v,m):
    if not v:raise AssertionError(m)
def exact(name,n,d):
    b=(P/name).read_bytes();need(pin(b)==dict(bytes=n,sha256=d),'frozen '+name);return b
def unzip(packed,want):
    d=zlib.decompressobj();raw=d.decompress(packed,want['bytes']+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail,'complete bounded stream')
    raw+=d.flush();need(pin(raw)==want,'decoded full bytes');return raw
def inverse(raw,expected_count,after=None):
    q=json.loads(raw);before=q['before']['whole_utf8'].encode();target=q['after']['whole_utf8'].encode()
    need(pin(before)==ident(q['before']) and pin(target)==ident(q['after']),'whole inverse endpoints')
    need(len(q['edits'])==expected_count and q['whole_forward_and_reverse'] is True,'whole inverse population')
    b=before
    for e in q['edits']:
        old,new=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset']
        need(pin(b)==e['input'] and b[at:at+len(old)]==old,'forward input')
        b=b[:at]+new+b[at+len(old):];need(pin(b)==e['output'],'forward output')
    need(b==target,'entire forward')
    for e in reversed(q['edits']):
        old,new=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset']
        need(pin(b)==e['output'] and b[at:at+len(new)]==new,'inverse input')
        b=b[:at]+old+b[at+len(new):];need(pin(b)==e['input'],'inverse output')
    need(b==before and (after is None or target==after),'entire inverse and requested new bytes')
    return before,target
launch_raw=exact('installation/LAUNCH.json',126712,'4c31f48a00e294ecb9df90964e9234585a5ef3ad9fbd9228a733113ef8519f39')
source=exact('installation/INSTALL.py',12703,'fcb887fee74a3e21c47cdf12033595cfc2cb599dce08373573028cdb2674f0d9')
launch=json.loads(launch_raw)
need(launch['args']==['-I','-S','-B','-c',source.decode()],'full installer source launch')
need(launch['host']=='ai395' and launch['executable']=='/usr/bin/python3' and launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19 and 'cpu_quota_percent' not in launch,'original installer limits')
node=next(n for n in ast.parse(source).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='FIXED')
fixed=json.loads(ast.literal_eval(node.value.args[0]))
transport=launch['stdin'].encode();need(pin(transport)==fixed['transport'] and len(transport)<=1048576,'complete transport')
t=json.loads(transport);packed=base64.b64decode(t['base64'],validate=True)
need(base64.b64encode(packed).decode()==t['base64'] and pin(packed)==fixed['compressed']==t['compressed'],'complete packed input')
raw=unzip(packed,fixed['bundle']);need(t['decoded']==fixed['bundle'],'decoded identity');bundle=json.loads(raw)
files={}
for row in bundle['files']:
    name=row['name'];b=row['whole_utf8'].encode()
    need(name not in files and pin(b)==ident(row)==ident(fixed['files'][name]),'entire file '+name)
    need(row['path']==fixed['root']+'/'+name,'fixed file path')
    need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob']==fixed['files'][name]['git_blob'],'full Git blob')
    if name.endswith('.py'):ast.parse(b);compile(b,name,'exec')
    else:json.loads(b)
    files[name]=b
need(set(files)==set(fixed['files']) and len(files)==bundle['file_count']==15 and sum(map(len,files.values()))==bundle['total_bytes']==377604,'complete15 population')
need(sum(n.endswith('.py') for n in files)==3,'3 syntax checks')
old_readonly,new_readonly=inverse(files['READONLY_WHOLE_INVERSE.json'],6,files['CURRENT_READONLY_MACHINE_BINDING.py'])
inverse(files['READONLY_ACTUAL_ENDPOINT_INVERSE.json'],1,new_readonly)
old_wrapper,new_wrapper=inverse(files['REPLAY_WRAPPER_WHOLE_INVERSE.json'],2,files['RUN_READONLY_MACHINE.py'])
need(pin(old_wrapper)==dict(bytes=44712,sha256='05b86f1d455463c15ad74c47750b2f9eaa9de9b099ed3f62566195bc61be75d7'),'genuine original wrapper')
need(old_wrapper[:28998]==new_wrapper[:28998] and pin(new_wrapper[:28998])==dict(bytes=28998,sha256='3647c6101ceb39b89dc91a5121125ed94bddb0876e9e5eec83999e63efd7fea7'),'entire original definition prefix')
start,end=b'\nneed(sys.flags.isolated and sys.flags.no_site',b'R = {'
oldguard=old_wrapper[old_wrapper.index(start):old_wrapper.index(end,old_wrapper.index(start))]
newguard=new_wrapper[new_wrapper.index(start):new_wrapper.index(end,new_wrapper.index(start))]
need(oldguard==newguard,'entire original isolation resource and IO guard')
installer_inverse=exact('installation/WHOLE_INSTALLER_INVERSE.json',50366,'37eb81aa044b44207306c6d17123b82c08c54029e7ddcbbea8ae6dec91a47ec9')
inverse(installer_inverse,8,source)
chunks=[];at=0
for i in range(5):
    q=json.loads((P/('installation/WHOLE_LAUNCH_INVERSE.part%02d.json'%i)).read_bytes())
    need(q['part_index']==i and q['part_count']==5 and q['offset']==at,'all transport part positions')
    b=base64.b64decode(q['base64'],validate=True);need(pin(b)==q['part'],'full transport part')
    chunks.append(b);at+=len(b)
packed=b''.join(chunks);need(pin(packed)==q['compressed']==dict(bytes=1644343,sha256='afe7acbbd7e58b894ddbb49063314aa50f4b1cdb2ce3b8ea09897d02349a64cc'),'whole inverse transport')
whole_launch=unzip(packed,q['decoded']);need(pin(whole_launch)==dict(bytes=2222251,sha256='cba4e26d9c9a5ea5633e0c87556c4c7891d279b87d59c6be57c1b5dd067d0d28'),'entire original launch inverse')
qinv=json.loads(whole_launch);inverse(whole_launch,len(qinv['edits']),launch_raw)
replay=files['REPLAY_LAUNCH.json'];a,b=inverse((P/'prepared/REPLAY_LAUNCH_WHOLE_INVERSE.json').read_bytes(),1,replay)
a,b=json.loads(a),json.loads(b)
need({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}=={'args','stdin','idempotency_key'},'only3 permitted launch leaves')
need(b['args']==['-I','-S','-B','-c',new_wrapper.decode()] and b['stdin'].encode()==files['REPLAY_REQUEST.ready.json'],'complete replay launch')
need(b['timeout_seconds']==600 and b['memory_max_bytes']==4294967296 and b['nice']==19 and b['env']=={} and 'cpu_quota_percent' not in b,'original replay resources')
req=json.loads(files['REPLAY_REQUEST.ready.json']);ro=json.loads(files['READONLY_REQUEST.ready.json'])
need(req['native']==ro['native']==fixed['native'] and req['source_index']==ro['source_index']==fixed['source_index'],'same native/source')
need(ro['actual_report']==fixed['actual_report'] and ro['actual_proof']==fixed['actual_proof'],'genuine entire machine proof endpoint')
need(req['full_SOURCE_admission'] is None and req['numerical_qualification'] is None,'preserve qualification scope')
for kind in ('START','STATUS','STREAMS'):need(files['MACHINE_'+kind+'.raw.json']==(P/'inputs'/(kind+'.actual.raw.json')).read_bytes(),'genuine original receipt '+kind)
status=json.loads(files['MACHINE_STATUS.raw.json']);need(status['job_id']=='1a2c61087e0-49c7-1f5aa' and status['state']=='succeeded' and status['exit_code']==0 and not status['timed_out'] and status['output_complete'] and status['output_durable'],'durable original machine pass')
out=dict(schema='r54.smallint-classify.root-readonly-package-review.v1',status='PASS_COMPLETE15_CONTROLS_GENUINE_MACHINE_AND_ALL_WHOLE_INVERSES',installation_launch=pin(launch_raw),replay_launch=pin(replay),bundle=pin(raw),complete_files=15,file_bytes=377604,AST=3,readonly_whole_inverse_edits=6,wrapper_edits=2,installer_edits=8,complete_launch_inverse=pin(whole_launch),original_definition_prefix=pin(new_wrapper[:28998]),resource_and_IO_guard=pin(newguard),original_machine_job=status['job_id'],native=req['native'],readonly_replay_executed=False,full_SOURCE_admission=None,numerical_qualification=None)
dest=Path(__file__).with_name('ROOT_READONLY_PACKAGE_REVIEW.json');dest.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=out['status'],report=dict(path=str(dest),**pin(dest.read_bytes()))),sort_keys=True))
