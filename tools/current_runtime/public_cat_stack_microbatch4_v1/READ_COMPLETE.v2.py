import argparse,base64,copy,hashlib,importlib.util,io,json,pathlib,stat,struct,time,zipfile,zlib

INDEX=(3720,'028c2289788706911940e6602e457acc83076818e5f873d563ec7338a09bd37b')
ARCHIVE=(1249377,'0f177a40fb92fd6f7e6ad12646f36e69b4a689cd161d5fb6e5bb2e5407d0ffc7')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(b):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,'duplicate JSON member');d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def equal(a,b,m):need(enc(a)==enc(b),m)
def check(b,w):
 p=pin(b)
 for k in ('bytes','sha256','git_blob_sha'):
  if k in w:need(type(p[k])is type(w[k])and p[k]==w[k],'whole fixed '+k)
 return p
def safe(n):
 p=pathlib.PurePosixPath(n);need(type(n)is str and n and not p.is_absolute()and '\\'not in n and all(x not in('','.','..')for x in n.split('/')),'safe distinct member');return n
def load(p,name,want):
 b=p.read_bytes();check(b,want);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--index',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);a=ap.parse_args();start=time.monotonic()
 rawi=a.index.read_bytes();need((len(rawi),hashlib.sha256(rawi).hexdigest())==INDEX,'fixed complete index');idx=parse(rawi)
 a.output.mkdir(parents=True,exist_ok=False);assembled=bytearray();part_rows=[]
 for row in idx['parts']:
  raw=(a.index.parent/safe(row['path'])).read_bytes();check(raw,row);v=parse(raw);need(v['schema']=='heptatorch.exact-base64-transport.v1'and type(v['offset'])is int and v['offset']==len(assembled),'contiguous exact part')
  b=base64.b64decode(v['base64'],validate=True);need(base64.b64encode(b).decode()==v['base64'],'canonical complete base64');check(b,v['content']);check(b,row['decoded']);assembled.extend(b);need(len(assembled)<=16777216,'archive input cap');part_rows.append({'path':row['path'],'encoded':pin(raw),'decoded':pin(b)})
 whole=bytes(assembled);check(whole,idx['archive']);need((len(whole),hashlib.sha256(whole).hexdigest())==ARCHIVE,'fixed whole archive')
 original_archive=a.index.parent/'COMPLETE_ORIGINALS.zip'
 if original_archive.exists():need(whole==original_archive.read_bytes(),'whole original archive byte identity when present')
 with (a.output/'COMPLETE_ORIGINALS.zip').open('xb')as recovered:need(recovered.write(whole)==len(whole),'complete reconstructed archive write')
 need((a.output/'COMPLETE_ORIGINALS.zip').read_bytes()==whole,'whole reconstructed archive readback')
 footer=struct.unpack('<4s4H2IH',whole[-22:]);need(footer[:3]==(b'PK\x05\x06',0,0)and footer[3]==footer[4]==183 and footer[-1]==0 and footer[5]+footer[6]==len(whole)-22,'exact whole ZIP EOF and directory')
 bodies={};member_rows=[];local=0;total=0
 with zipfile.ZipFile(io.BytesIO(whole))as z:
  infos=z.infolist();need(len(infos)==len({i.filename for i in infos})==183 and not z.comment,'entire unique member population')
  for info in infos:
   safe(info.filename);need(not info.is_dir()and info.header_offset==local and info.compress_type==8 and info.flag_bits==0,'complete local order/flags')
   fields=struct.unpack_from('<4s5H3I2H',whole,local);need(fields[:4]==(b'PK\x03\x04',20,0,8)and fields[6:9]==(info.CRC,info.compress_size,info.file_size),'full local/central metadata')
   name=info.filename.encode();need(fields[-2:]==(len(name),0)and whole[local+30:local+30+len(name)]==name,'exact UTF8 name and no local extra')
   begin=local+30+len(name);end=begin+info.compress_size;need(end<=footer[6]and info.file_size<=16777216,'bounded exact member extent')
   d=zlib.decompressobj(-15);b=d.decompress(whole[begin:end],info.file_size+1)
   need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==info.file_size and (zlib.crc32(b)&0xffffffff)==info.CRC and z.read(info)==b,'whole raw DEFLATE EOF and all CRC bytes')
   need(info.create_system==3 and stat.S_ISREG(info.external_attr>>16)and not info.extra and not info.comment,'ordinary precise ZIP permissions')
   bodies[info.filename]=b;member_rows.append({'path':info.filename,'content':pin(b),'mode':stat.S_IMODE(info.external_attr>>16),'local_start':local,'compressed_end':end,'crc32':info.CRC})
   local=end;total+=len(b);need(total<=67108864,'whole decoded cap')
  need(local==z.start_dir==footer[6],'complete local coverage before central directory')
 rawm=bodies['MANIFEST.json'];check(rawm,idx['manifest']);need(rawm==(a.index.parent/'MANIFEST.json').read_bytes(),'complete fixed manifest bytes');m=parse(rawm)
 need(m['files_count']==idx['original_files']==182 and set(bodies)=={'MANIFEST.json'}|{'originals/'+n for n in m['files']},'whole selected original population')
 need(sum(r['content']['bytes']for r in m['files'].values())==m['bytes']==idx['original_bytes']==14029465,'all original bytes')
 by_member={r['path']:r for r in member_rows}
 root=a.output/'restored';restored=[]
 for n,w in m['files'].items():
  b=bodies['originals/'+n];check(b,w['content']);need(by_member['originals/'+n]['mode']==w['mode'],'captured original permission')
  p=root/safe(n);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:need(f.write(b)==len(b),'whole restored write')
  p.chmod(w['mode']);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==w['mode'],'complete restored original bytes/mode');restored.append({'member':n,'content':pin(b),'old_physical_identity_inherited':False})
 # Every numeric observation and raw native frame below is read from the archive.
 original=root/'original-preparation-and-failures';newref=root/'actual-reference86873';native=root/'actual-native39340';controls=root/'native39340-controls/controls'
 qraw=(root/'native39340-controls/NATIVE_REQUEST.v3.json').read_bytes();q=parse(qraw);oldref=parse((original/'actual-reference4-v1/result/REPORT.json').read_bytes());oldterm=parse((original/'actual-reference4-v1/process/TERMINAL.json').read_bytes())
 need(oldref['status'].startswith('FAIL')and oldterm['exit_code']==1,'original46327 failure retained')
 old2=parse((original/'actual-reference4-v2/result/REPORT.json').read_bytes());need(old2['status'].startswith('FAIL')and not (original/'actual-reference4-v2/process/TERMINAL.json').exists(),'original30609 failure/missing terminal retained')
 gap=parse((original/'REFERENCE_v2_TERMINAL_CAPTURE_GAP.json').read_bytes())
 ref=parse((newref/'result/REPORT.json').read_bytes());rt=parse((newref/'process/TERMINAL.json').read_bytes());nr=parse((native/'result/REPORT.json').read_bytes());nt=parse((native/'process/TERMINAL.json').read_bytes())
 need(ref['status']=='PASS_ACTUAL_FIXED_TORCH_ALL4_PUBLIC_MICROBATCH_CASES'and ref['completed_cases']==ref['passed_cases']==4 and ref['completed_stages']==36 and ref['site_before']==ref['site_after'],'complete reference and two whole site checks')
 need(nr['status']=='PASS_ACTUAL_NATIVE_ALL4_PUBLIC_MICROBATCH_CASES'and nr['completed_cases']==nr['passed_cases']==4 and nr['completed_stages']==36 and nr['frames']==14480 and nr['public53_successes']==36,'whole native result')
 for terminal,report in [(rt,ref),(nt,nr)]:
  need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['exit_code']==0 and terminal['child_reaped']is True and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['cleanup_complete']is True and terminal['timed_out']is False and terminal['retry_count']==0,'original true terminal and cleanup')
  need(terminal['actual_child_CPU_seconds']<=90 and terminal['complete_final_readback_elapsed_seconds']<=150 and report['observed_original_resource_bounds']is True,'all observed original CPU/wall bounds')
 need(rt['worker_report']==pin((newref/'result/REPORT.json').read_bytes())and nt['worker_report']==pin((native/'result/REPORT.json').read_bytes()),'exact terminal-to-report identities')
 by_control={pathlib.Path(r['path']).name:r['content']for r in q['control_inputs']if r['path'].endswith('.py')}
 C=load(controls/'JOIN_COMMON.py','microbatch_custody_common',by_control['JOIN_COMMON.py']);P=load(controls/'PROC_EXIT_NATIVE_HELPERS.v2.py','microbatch_custody_transport',by_control['PROC_EXIT_NATIVE_HELPERS.v2.py']);A=load(controls/'MICROBATCH_TRACE_AUDIT.py','microbatch_custody_audit',by_control['MICROBATCH_TRACE_AUDIT.py'])
 plan=parse((original/'PREDECLARED_MICROBATCH4.json').read_bytes());need(len(plan['cases'])==4,'complete original four cases')
 proofs=[];totals={'cases':0,'stages':0,'frames':0,'public53':0,'joins':0,'backwards':0,'root_edge_queries':0,'graph_cycles':0}
 for spec,r,n in zip(plan['cases'],ref['cases'],nr['cases']):
  equal(spec,r['spec'],'exact reference case');equal(spec,n['spec'],'exact native case');number=spec['case'];filename='case-%02d.RESULT.json'%number
  need((newref/'result'/filename).read_bytes()==(original/'actual-reference4-v1/result'/filename).read_bytes(),'old completed observations equal whole new reference file')
  equal(parse((newref/'result'/filename).read_bytes()),r,'whole reference case/report join');equal(parse((native/'result'/filename).read_bytes()),n,'whole native case/report join')
  need(len(r['stages'])==len(n['stages'])==9 and n['finish_ok']is True,'all original nine stages and normal native completion')
  comparisons=[]
  for rs,ns in zip(r['stages'],n['stages']):
   need(rs['label']==ns['label']and ns['differences']==[],'same stage and no recorded difference');diff=C.differences(ns['observation'],rs['observation']);need(not diff,'whole independently compared observation')
   comparisons.append({'label':rs['label'],'complete_observation':pin(C.enc(rs['observation'])),'all_fields_equal':True})
  wire=A.audit(C,P,native/'result'/('case-%02d'%number),copy.deepcopy(n),q['image']['content']);equal(wire,n['wire'],'whole complete original frame-auditor replay')
  proofs.append({'case':number,'stages':comparisons,'complete_recomputed_wire':wire,'whole_recorded_wire_equal':True})
  totals['cases']+=1;totals['stages']+=9;totals['frames']+=wire['frames'];totals['public53']+=len(wire['public53_frames']);totals['joins']+=len(wire['joins']);totals['backwards']+=len(wire['backwards']);totals['root_edge_queries']+=wire['root_edge_queries'];totals['graph_cycles']+=len(wire['complete_parent_cycles'])
 need(totals=={'cases':4,'stages':36,'frames':14480,'public53':36,'joins':12,'backwards':12,'root_edge_queries':171,'graph_cycles':36},'whole complete actual application census')
 cm=parse((root/'original-bindings/CLIENT14_MANIFEST.json').read_bytes());need(len(cm)==14 and set(cm)=={p.name for p in(root/'client14').iterdir()},'complete unchanged fourteen-file client')
 for name,w in cm.items():check((root/'client14'/name).read_bytes(),w)
 binding_relation=parse((root/'native39340-controls/COMPLETE_BINDING_RELATION.json').read_bytes())
 need(binding_relation['historical_raw_binding'].encode()==(root/'original-bindings/NATIVE_IMAGE_BINDING.json').read_bytes()and binding_relation['new_raw_binding'].encode()==(root/'native39340-controls/NATIVE_IMAGE_BINDING.json').read_bytes(),'both complete binding texts preserved')
 proof={'schema':'heptatorch.microbatch4.complete-observation-and-original-wire-readback.v1','totals':totals,'cases':proofs,'all_case_observations_type_sensitive_equal':True,'all_original_complete_wire_results_equal':True,'native_or_Torch_or_source_VM_reexecuted':False}
 proof_raw=enc(proof);(a.output/'COMPLETE_READBACK_PROOF.json').write_bytes(proof_raw);packed=zlib.compress(proof_raw,9);(a.output/'COMPLETE_READBACK_PROOF.json.zlib').write_bytes(packed)
 report={'schema':'heptatorch.microbatch4.complete-originals-independent-readback.v1','status':'PASS_ALL183_MEMBERS_AND_COMPLETE4_36_ACTUAL_OBSERVATION_WIRE_REPLAY',
  'index':pin(rawi),'archive':pin(whole),'manifest':pin(rawm),'parts':part_rows,'members':member_rows,'restored_originals':restored,'totals':totals,
  'proof':{'raw':pin(proof_raw),'zlib':pin(packed)},'actual_reference86873_report':pin((newref/'result/REPORT.json').read_bytes()),'actual_native39340_report':pin((native/'result/REPORT.json').read_bytes()),
  'old_reference46327_resource_failure_preserved':True,'old_reference30609_outer_terminal_missing_preserved':True,'raw64bit_fields_unchanged':True,
  'new_restored_files_do_not_inherit_original_physical_identity':True,'native_reexecuted':False,'Torch_reexecuted':False,'source_VM_executed':False,
  'aggregate_cgroup_qualification':False,'beyond_fixed_F32_case_domain_qualification':False,'elapsed_seconds':time.monotonic()-start}
 (a.output/'REPORT.json').write_bytes(enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report)),'proof':report['proof'],'totals':totals}))
if __name__=='__main__':main()
