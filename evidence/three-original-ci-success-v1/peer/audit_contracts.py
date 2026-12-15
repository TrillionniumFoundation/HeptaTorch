"""Exact original manifest selections and historical metadata, read-only."""
from audit_archive import *
def select_archive(root,a,parts):
 m=a['members'];r=doc(parts['archive-report.json']);c=doc(body(root,m,'input-census.json'));entries=c['entries']
 need(c['files']==len(entries)==6590 and c['bytes']==sum(x['bytes']for x in entries.values())==r['input_bytes']and r['input_files']==6590,'whole original6590 census')
 src=body(root,m,'payload/source/tools/ci/select60003_corrected2364_recomparison_v1/archive.py').decode();tree=ast.parse(src)
 nodes=[n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=='compact'];need(len(nodes)==1,'one original compact selector')
 n=nodes[0];segment=''.join(src.splitlines(keepends=True)[n.lineno-1:n.end_lineno]);ns={}
 exec(compile(textwrap.dedent(segment),'unchanged-select-compact-selector','exec'),ns)
 names={k for k in entries if ns['compact'](k)}
 need(set(m)=={'payload/'+k for k in names}|{'input-census.json'},'all original selected members')
 for name in names:
  row=entries[name];x=m['payload/'+name]
  need({k:x['identity'][k]for k in ('bytes','sha256')}=={k:row[k]for k in ('bytes','sha256')}and x['mode']==row['mode']and x['type']=='0','selected original '+name)
  need(row['physical'][4]==row['bytes']and stat.S_IMODE(row['physical'][2])==row['mode']and row['physical'][3]==1,'original physical metadata coherent')
 need(r['status']=='PASS_EXACT_NEW_READER_ARCHIVES_ONLY'and r['original_bytes_unchanged']is True and r['native_executed']is False and r['Torch_executed']is False,'original archive boundary')
 match(parts['compact.tar.gz'],r['archives']['compact'],'whole select compact tar')
 need(r['archives']['compact']['members']==len(m)and r['archives']['compact']['payload_files']==len(names)==211,'entire selected count')
 return dict(original_census_entries=6590,selected_entries=211,omitted_entries=6379,complete_census_pin=fact(body(root,m,'input-census.json')),archive_report_pin=fact(parts['archive-report.json']),unchanged_selector=fact(segment.encode()),full_archive_body_read=False)
def slice_archive(root,a,parts):
 m=a['members'];r=doc(parts['archive-report.json']);c=doc(body(root,m,'input-census.json'));sel=c['entries'];allrows=c['complete_original_census']
 need(r['original_entries']==allrows and len(allrows)==44835,'whole original slice census')
 roots=('capture','evidence','reference-repository','frozen-sources','stage-processes','source-before.json','source-after.json','production-recovery','native-admission.json','reference-comparison.json')
 need(c['declared_compact_roots']==list(roots)and c['explicit_omitted_roots']==['reference','private-reference','wheels','production-originals'],'literal compact scope')
 need(sel=={k:v for k,v in allrows.items()if PurePosixPath(k).parts[0]in roots}and len(sel)==210 and c['omitted_entries']==sorted(set(allrows)-set(sel)),'exact original selection/omission')
 need(set(m)=={'payload/'+k for k in sel}|{'input-census.json'},'complete selected namespace')
 for name,row in sel.items():
  x=m['payload/'+name];need(x['mode']==row['mode']and x['uid']==row['uid']and x['gid']==row['gid'],'original TAR mode/uid/gid')
  need(Decimal(x['pax_headers']['mtime'])*1000000000==row['physical'][5]and stat.S_IMODE(row['physical'][2])==row['mode'],'lossless original nanoseconds/mode')
  if row['kind']=='file':need(x['type']=='0'and {k:x['identity'][k]for k in ('bytes','sha256')}=={k:row[k]for k in ('bytes','sha256')}and row['physical'][4]==row['bytes'],'complete selected file')
  elif row['kind']=='directory':need(x['type']=='5','original directory')
  else:need(row['kind']=='symlink'and x['type']=='2'and x['linkname']==row['target'],'original link kind/text')
 total=sum(v.get('bytes',0)for v in sel.values());regular=sum(v['kind']=='file'for v in sel.values());need((regular,total)==(155,46813869),'all slice regular bytes')
 need(r['status']=='PASS_COMPLETE_AND_EXPLICIT_COMPACT_ARCHIVE'and r['native_executed']is False and r['Torch_executed']is False,'archive no product execution')
 match(parts['compact-reference.tar.gz'],r['compact'],'whole compressed slice compact')
 for key,names in [('compact',('input_entries','input_regular_files','input_bytes')),('compact_readback',('entries','regular_files','bytes'))]:need([r[key][k]for k in names]==[210,regular,total],'original archive/reread totals')
 need(r['compact_readback']['full_readback']is True and r['compact_readback']['symlink_targets_preserved_without_following']is True,'link boundary')
 return dict(original_census_entries=44835,selected_entries=210,regular_files=155,symlinks=8,selected_regular_bytes=total,omitted_entries=44625,complete_census_pin=fact(body(root,m,'input-census.json')),archive_report_pin=fact(parts['archive-report.json']),lossless_historical_ns_verified=True,full_archive_body_read=False)
def diagonal_archive(root,a,parts):
 r=doc(parts['manifest.json']);m=a['members'];need(r['schema']=='heptatorch-evidence-archive-v1'and len(r['members'])==31,'diagonal manifest')
 expected={x['path']:x for x in r['members']};need(set(expected)==set(m),'entire diagonal member set')
 for name,row in expected.items():
  x=m[name];need(int(row['mode'],8)==x['mode']and row['uid']==x['uid']and row['gid']==x['gid'],'original mode/owner')
  need(Decimal(x['pax_headers']['mtime'])*1000000000==row['mtime_ns'],'lossless original timestamp')
  if row['kind']=='file':need(x['type']=='0'and x['identity']['bytes']==row['size']and x['identity']['sha256']==row['sha256'],'all original member bytes')
  else:need(row['kind']=='directory'and x['type']=='5','original directory')
 need(r['archive']['size']==len(parts['native-evidence.tar'])and r['archive']['sha256']==fact(parts['native-evidence.tar'])['sha256'],'whole original TAR')
 sums={line.split('  ',1)[1]:line.split('  ',1)[0]for line in parts['SHA256SUMS'].decode().splitlines()}
 need(sums=={n:fact(parts[n])['sha256']for n in ('native-evidence.tar','manifest.json')},'complete checksum file')
 need(r['missing_inputs']==['runner-temp/diagonal60005-source-cold/failure.json']and not any(n.endswith('/failure.json')for n in m),'literal absent failure artifact')
 return dict(manifest_pin=fact(parts['manifest.json']),checksum_pin=fact(parts['SHA256SUMS']),all31_entries_verified=True,historical_ns_preserved=True,full_artifact_body_read=False)
