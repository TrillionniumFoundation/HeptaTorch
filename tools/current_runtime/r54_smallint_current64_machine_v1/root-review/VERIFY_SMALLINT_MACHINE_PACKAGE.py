"""Read the complete frozen machine package and replay its original38 edits."""
import ast, base64, hashlib, json, zlib
from pathlib import Path
P=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/smallint-machine-v1')
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r): return {k:r[k] for k in ('bytes','sha256')}
launch_raw=(P/'installation-transport/LAUNCH.json').read_bytes()
assert pin(launch_raw)==dict(bytes=611580,sha256='c344ef3ae0c8d34ad7766aa6b47a77efd21b053fd32f25c9aeb420f65eb1380f')
source=(P/'installation-transport/INSTALL.py').read_bytes()
assert pin(source)==dict(bytes=13233,sha256='b44c458b000c1f73060658b2bd245582061acb5c133d761ba7366dd2b3abd794')
fixed_node=next(n for n in ast.parse(source).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='FIXED')
fixed=json.loads(ast.literal_eval(fixed_node.value.args[0])); launch=json.loads(launch_raw)
assert launch['args']==['-I','-S','-B','-c',source.decode()]
assert launch['host']=='ai395' and launch['executable']=='/usr/bin/python3' and launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19 and 'cpu_quota_percent' not in launch
transport=launch['stdin'].encode(); assert pin(transport)==fixed['transport'] and len(transport)<=1048576
t=json.loads(transport); packed=base64.b64decode(t['base64'],validate=True)
assert base64.b64encode(packed).decode()==t['base64'] and pin(packed)==fixed['compressed']==t['compressed']
d=zlib.decompressobj(); raw=d.decompress(packed,fixed['bundle']['bytes']+1)
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==fixed['bundle']==t['decoded']
q=json.loads(raw); assert len(q['files'])==q['file_count']==25
files={}; syntax=[]
for row in q['files']:
    name=row['name']; body=row['whole_utf8'].encode()
    assert name not in files and row['path']==fixed['root']+'/'+name
    assert pin(body)==ident(row)==ident(fixed['files'][name])
    assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==row['git_blob']==fixed['files'][name]['git_blob']
    if name.endswith('.py'): ast.parse(body); compile(body,name,'exec'); syntax.append(name)
    else: json.loads(body)
    files[name]=body
assert set(files)==set(fixed['files']) and len(syntax)==7 and sum(map(len,files.values()))==q['total_bytes']==1535370
a=json.loads(files['MACHINE_ADAPTATION.json']); old=files['ORIGINAL_MACHINE_READBACK.py']; new=files['CURRENT_MACHINE_READBACK.py']
assert pin(old)==a['before'] and pin(new)==a['after']; current=old
for row in a['replacements']:
    before,after=row['before_utf8'].encode(),row['after_utf8'].encode()
    assert current.count(before)==1; current=current.replace(before,after,1)
assert current==new and len(a['replacements'])==38
for row in reversed(a['replacements']):
    before,after=row['before_utf8'].encode(),row['after_utf8'].encode()
    assert current.count(after)==1; current=current.replace(after,before,1)
assert current==old
blocks=[]
for row in a['preserved_blocks']:
    start,end=row['start_utf8'].encode(),row['end_utf8'].encode()
    before=old[old.index(start):old.index(end)]; after=new[new.index(start):new.index(end)]
    assert before==after and pin(before)==row['identity']
    blocks.append(dict(name=row['name'],**pin(before)))
assert len(blocks)==4 and [r['bytes'] for r in blocks]==[2467,2331,6695,962]
req=json.loads(files['REQUEST.ready.json']); machine=json.loads(files['LAUNCH.ready.json'])
assert machine['args']==['-I','-S','-B','-c',new.decode()] and machine['stdin'].encode()==files['REQUEST.ready.json']
assert machine['timeout_seconds']==600 and machine['memory_max_bytes']==4294967296 and machine['nice']==19 and machine['env']=={} and 'cpu_quota_percent' not in machine
limits=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
assert req['limits']==limits==fixed['limits'] and req['ready'] is True
assert req['native']==fixed['native'] and req['native']['bytes']==16777216 and req['native']['sha256']=='91e7b3342cafa19afb03d7305831f6303d4e61dae1503b5ad1b42d7ef067896a'
assert req['cold_execution']['job_id']=='1a2c5f42426-49c7-1f0cc' and req['full_SOURCE_admission'] is None and req['numerical_qualification'] is None
start=json.loads(files['SUPERVISED65_START.raw.json']); status=json.loads(files['SUPERVISED65_STATUS.raw.json']); streams=json.loads(files['SUPERVISED65_STREAMS.raw.json'])
assert start['job']['id']==status['job_id']==streams['job_id']==req['cold_execution']['job_id']
assert start['job']['launch_state']=='launched' and status['state']=='succeeded' and status['exit_code']==0 and not status['timed_out']
assert status['output_complete'] and status['output_durable'] and status['terminal_publication_confirmed']
for key in ('stdout','stderr'):
    s=streams[key]; assert s['eof'] and s['offset']==0 and s['next_offset']==s['size'] and bytes.fromhex(s['bytes_hex'])==s['text'].encode()
fact=json.loads(streams['stdout']['text'].strip().splitlines()[-1]); assert fact['native']==req['native'] and fact['report']==req['cold_report'] and fact['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD'
unbound=json.loads(files['READONLY_REQUEST.unbound.json']); assert unbound['actual_report'] is None and unbound['actual_proof'] is None
report=dict(schema='r54.smallint-classify.root-machine-package-review.v1',status='PASS_ALL25_FULL_FILES_ORIGINAL38_EDITS_AND_GENUINE65_RECEIPTS',installation_launch=pin(launch_raw),transport=pin(transport),bundle=pin(raw),file_count=25,total_source_bytes=1535370,python_AST=7,whole_forward_reverse_edits=38,four_whole_original_blocks=blocks,actual65_job=status['job_id'],native=req['native'],limits=limits,machine_launch=pin(files['LAUNCH.ready.json']),machine_executed=False,readonly_actual_report=None,readonly_actual_proof=None,full_SOURCE_admission=None,numerical_qualification=None)
out=Path(__file__).with_name('ROOT_MACHINE_PACKAGE_REVIEW.json'); out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],report=dict(path=str(out),**pin(out.read_bytes()))),sort_keys=True))
