def validate_package():
 lock_raw=(HERE/'source-lock.json').read_bytes();lock=json.loads(lock_raw);expected={r['path']for r in lock['files']}|{'source-lock.json'}
 need(len(expected)==19 and len(lock['files'])==18 and not any(p.is_symlink()for p in HERE.rglob('*'))and {p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==expected,'complete19 portable native source files')
 source={};files={}
 for row in lock['files']:
  p=HERE/row['path'];s=p.lstat();raw=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(raw)=={k:row[k]for k in ('bytes','sha256')}and p.lstat()==s,'whole unchanged portable source mode and bytes');source[row['path']]=raw;files[row['path']]=pin(raw)
 files['source-lock.json']=pin(lock_raw)
 old_lock=json.loads(source['basis-current-source-lock.json']);need(pin(source['basis-current-source-lock.json'])==dict(bytes=1594,sha256='6dc4d2d0aa66c2d624ac3aa73393851a3b87c9230c87a581ea1875b41dc7efd6')and len(old_lock['files'])==10,'whole original eleven-source lock')
 remap={'guard.py':'basis-current-guard.py','source_evidence.py':'basis-current-source_evidence.py','source_check.py':'basis-current-source_check.py'}
 for row in old_lock['files']:need(pin(source[remap.get(row['path'],row['path'])])=={k:row[k]for k in ('bytes','sha256')},'every complete original source preserved')
 for name in ('build','guard'):
  before=source['basis-retain800-'+name+'.py'];after=source[remap.get(name+'.py',name+'.py')];inverse(before,after,json.loads(source[name+'-inverse.json']))
  for fn in (('pin','projection_inputs','save','run')if name=='build'else ('pin','projection_inputs','save')):need(node(before,fn)==node(after,fn),'unchanged entire original '+name+'/'+fn+' AST')
 for name,record in [('guard','guard-portable-inverse.json'),('source_evidence','source-evidence-portable-inverse.json'),('source_check','source-check-portable-inverse.json')]:inverse(source['basis-current-'+name+'.py'],source[name+'.py'],json.loads(source[record]))
 for fn in ('pin','projection_inputs','save'):need(node(source['basis-current-guard.py'],fn)==node(source['guard.py'],fn),'whole original guard helper remains unchanged '+fn)
 for fn in ('need','pin','ident','load','receipt'):need(node(source['basis-current-source_evidence.py'],fn)==node(source['source_evidence.py'],fn),'whole original source reader helper remains unchanged '+fn)
 need(pin(source['build.py'])==dict(bytes=6835,sha256='cb9503b2cfc919ed3314e4f5a542028c549e66d613dafc00fbeff8856f163c6a')and pin(source['basis-process.py'])==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original builder and supervisor')
 for name,raw in source.items():
  if name.endswith('.py'):ast.parse(raw)
 return dict(files=files,original_source_files=11,whole_historical_controller_inverses=2,whole_portable_controller_inverses=3,original_build_run_unchanged=True,original_reader_helpers_unchanged=True)

