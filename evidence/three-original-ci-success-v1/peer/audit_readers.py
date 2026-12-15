"""Explicit limited replay of original select core and slice inventory reader."""
from audit_observations import *
def select_semantics(root,m,official,strict,cases,public,output):
 base='payload/corrected2364/stages/select144-execution-v1/native';raw=body(root,m,base+'/cases.jsonl');rows=[doc(x)for x in raw.splitlines()]
 need(len(rows)==len(official)==144,'entire original native population');maps=[];count=0
 for i,row in enumerate(rows):
  need(row['index']==i//2 and row['session']=='case-%03d-%s'%(i//2,cases.RELEASE_ORDERS[i%2]),'literal original native session')
  frames=[doc(x)for x in body(root,m,base+'/'+row['session']+'/frames.jsonl').splitlines()]
  need(len({f['label']for f in frames})==len(frames)and [f['frame']for f in frames]==list(range(1,len(frames)+1)),'all unique ordered original frames')
  need(all(f['observed_status']==f['expected_status']for f in frames),'all original frame statuses');maps.append({f['label']:f for f in frames});count+=len(frames)
 local=root/'members/payload/source/tests/rankn_select_backward60003_corrected2364_recomparison_v1'
 compare=read(local/'compare_reference.py');text=compare.decode();start='    differences, domain_observations = [], []\n';end='    inp.recheck()\n'
 need(text.count(start)==text.count(end)==1,'unique exact core bounds');a=text.index(start);b=text.index(end,a);segment=text[a:b]
 tree=ast.parse(textwrap.dedent(segment));need(not any(isinstance(n,(ast.Import,ast.ImportFrom))for n in ast.walk(tree)),'pure unchanged core')
 numeric=module(local/'numeric.py','select_original_numeric');support=module(local/'support.py','select_original_support')
 ns=dict(native_rows=rows,official=official,native_frames=maps,cases=cases,public=public,numeric=numeric,s=support)
 exec(compile(textwrap.dedent(segment),'unchanged-select-strict-comparison-core','exec'),ns)
 mapping={'fields':'fields','snapshots':'snapshots','relations':'public_object_relations','empty_relations':'empty_storage_relations_observed_without_pointer_claim','shared_errors':'shared_public_error_comparisons','numeric_summary':'numeric_comparison','domain_observations':'rank65_outside_native_domain','coverage':'public_argument_coverage','differences':'differences'}
 need(ns['complete']is True and all(ns[k]==strict[v]for k,v in mapping.items()),'unchanged entire select semantic core reproduces original result')
 with(output/'select-original-comparison-core.py').open('xb')as f:f.write(segment.encode())
 return dict(status='PASS_UNCHANGED_SELECT_STRICT_CORE',native_cases=fact(raw),frames=count,compared_fields=ns['fields'],compared_snapshots=ns['snapshots'],shared_errors=ns['shared_errors'],original_complete_module=fact(compare),original_core_segment=fact(segment.encode()),core_dedent_transport_only=True,all_predicates_in_core_unchanged=True,core_start_byte=len(text[:a].encode()),core_end_byte=len(text[:b].encode()),exact_original_result_projection={v:ns[k]for k,v in mapping.items()},full_admission_reexecuted=False,Owner_body_redecoded=False,boundary='Complete native row/frame and official row semantic comparison only; whole Owner bodies, ELF and full private custody files are not in this compact.')
def bind_available(root,m,records,mapping):
 checked={};omitted={}
 for original,expected in records.items():
  candidates=[target+original[len(prefix):]for prefix,target in mapping if original.startswith(prefix)]
  candidates=[n for n in candidates if n in m and 'identity'in m[n]]
  if candidates:
   name=candidates[0];raw=body(root,m,name,expected)
   if 'physical'in expected:
    h=expected['physical'];need(h[4]==len(raw)and stat.S_IMODE(h[2])==m[name]['mode'],'original input mode/length')
   checked[original]=dict(member=name,identity=fact(raw))
  else:omitted[original]=expected
 return dict(checked=checked,omitted_original_records_content_pin=fact(encoded(omitted)),checked_count=len(checked),omitted_count=len(omitted),omitted_record_bodies_remain_in_original_comparison_JSON=True)
def slice_custody(root,m,report,strict):
 base='payload/capture/';records_raw=body(root,m,base+'records.json');records=doc(records_raw)
 actual={n[len(base):]:dict(bytes=r['identity']['bytes'],sha256=r['identity']['sha256'],mode=r['mode'])for n,r in m.items()if n.startswith(base)and 'identity'in r and n!=base+'records.json'}
 need(records['files']==actual,'entire capture record population/bytes/modes')
 runner=doc(body(root,m,base+'runner.json'));capture=doc(body(root,m,base+'capture.json'));startup=doc(body(root,m,base+'inputs.json'))
 need(capture['runner']==runner and runner['argv']==startup['child_argv']and runner['timeout_seconds']==900 and runner['pid']==report['pid']and capture['reference_report']==pair(body(root,m,base+'reference/report.json')),'actual original observer command/PID/report')
 stdout=body(root,m,base+'runner.stdout');need(doc(stdout.splitlines()[-1])=={k:report[k]for k in('status','cases','calls','snapshots','fields','captured_exceptions','population_sha256')},'literal original final official stdout')
 repo=root/'members/payload/reference-repository';inv=module(repo/'tests/rankn_half_arithmetic_v1/private_inventory.py','slice_unchanged_private_inventory')
 need(fact(read(repo/'tests/rankn_half_arithmetic_v1/private_inventory.py'))['sha256']==report['private_inventory_verifier_sha256'],'unchanged original complete inventory reader')
 saved={n:body(root,m,base+'reference/'+n,e)for n,e in report['private_inventory_files'].items()}
 before=inv.document(saved['private-installation-before.json']);after=inv.document(saved['private-installation-after.json'])
 need(before==after and saved['private-installation-before.json']==saved['private-installation-after.json'],'full original physical inventories equal')
 anchor=read(repo/'compatibility/pytorch-official-wheel-members.json')
 c1=inv.validate(before,saved['copied-environment-manifest.json'],report['environment_before'],repo)
 c2=inv.validate(after,saved['copied-environment-manifest.json'],report['environment_after'],repo)
 need(c1==c2 and c1['wheel_members']==12567 and c1['wheel_member_bytes']==751277549,'complete unchanged inventory reader passed')
 for rel,e in report['sources'].items():body(root,m,'payload/reference-repository/'+rel,e)
 oldroot=doc(body(root,m,'input-census.json'))['root']
 rebound=bind_available(root,m,strict['inputs'],[(oldroot+'/','payload/'),('/tmp/heptatorch_corrected2364_archive_recovery_ci_v1/','payload/production-originals/')])
 projected=doc(body(root,m,'payload/stage-processes/compare/runner.stdout').splitlines()[-1]);need(projected=={k:strict[k]for k in projected},'original comparison stdout exactly bound')
 return dict(status='PASS_COMPLETE_RETAINED_REFERENCE_CUSTODY_METADATA',record_manifest=fact(records_raw),original_process=fact(body(root,m,base+'runner.json')),private_inventory_counts=c1,private_inventory_reader=fact(read(repo/'tests/rankn_half_arithmetic_v1/private_inventory.py')),immutable_wheel_anchor=fact(anchor),before_after_full_bytes_equal=True,full_original_ns_inode_metadata_preserved=True,installed_bodies_locally_read=False,bound_original_comparison_inputs=rebound,boundary='Original observation/process bytes and every saved installation inventory record are validated. Installed binary bodies and native4033 are absent from compact and were not locally re-admitted.')
