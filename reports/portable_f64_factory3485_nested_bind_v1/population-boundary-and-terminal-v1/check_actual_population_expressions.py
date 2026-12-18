"""Evaluate the exact four population predicates; no copier or full reader call."""
import ast,hashlib,json,os,pathlib,stat,tempfile
R=pathlib.Path(__file__).resolve().parent
OUT=R/'actual-population-expressions-v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 OUT.mkdir();specs={
 'old_wrapper':('single-bind-v2/execute.py','no missing or extra deployed source or directory'),
 'new_wrapper':('population-boundary-v2/candidate-wrapper.py','no missing or extra deployed source or directory'),
 'old_copier':('deployment-v1/executed.py','exact deployed source population'),
 'new_copier':('population-boundary-v2/candidate-copier.py','exact deployed source population')}
 code={};records={}
 for name,(relative,label) in specs.items():
  raw=(R/relative).read_bytes();tree=ast.parse(raw)
  found=[x for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='need' and len(x.args)==2 and isinstance(x.args[1],ast.Constant) and x.args[1].value==label]
  assert len(found)==1;expr=ast.Expression(found[0].args[0]);ast.fix_missing_locations(expr)
  code[name]=compile(expr,str(R/relative),'eval',dont_inherit=True,optimize=0)
  records[name]=dict(path=str(R/relative),**pin(raw),predicate=ast.get_source_segment(raw.decode(),found[0].args[0]))
 rows=[]
 with tempfile.TemporaryDirectory(prefix='actual-census-expressions-') as temp:
  root=pathlib.Path(temp);(root/'nested').mkdir();(root/'inputs.json').write_bytes(b'{}\n');(root/'nested/file.py').write_bytes(b'pass\n');files={'inputs.json','nested/file.py'}
  def check(label,expected):
   env=dict(PACKAGE=root,Path=pathlib.Path,stat=stat,FILES=files,plan={'files':dict.fromkeys(files)},population=list(root.rglob('*')),expected_dirs={'nested'})
   actual={name:eval(value,dict(env)) for name,value in code.items()}
   assert actual==expected,(label,actual);rows.append(dict(label=label,actual=actual,expected=expected))
  yes=dict.fromkeys(code,True);no=dict.fromkeys(code,False)
  check('complete_regular_tree',yes)
  os.mkfifo(root/'extra-fifo');check('actual_fifo_counterexample',dict(old_wrapper=True,new_wrapper=False,old_copier=True,new_copier=False));(root/'extra-fifo').unlink()
  (root/'extra-directory').mkdir();check('actual_empty_directory_counterexample',dict(old_wrapper=False,new_wrapper=False,old_copier=True,new_copier=False));(root/'extra-directory').rmdir()
  (root/'extra-file').write_bytes(b'x');check('extra_regular_file',no);(root/'extra-file').unlink()
  (root/'extra-link').symlink_to(root/'inputs.json');check('symlink',no);(root/'extra-link').unlink()
  (root/'nested/file.py').unlink();check('missing_fixed_file',no);(root/'nested/file.py').write_bytes(b'pass\n')
  check('restored_complete_regular_tree',yes)
 result=dict(status='PASS_SEVEN_ACTUAL_SOURCE_EXPRESSION_CONTROLS_ONLY',records=records,cases=rows,
  complete_predicates_extracted_from_fixed_source=True,full_copier_executed=False,full_binding_executed=False,
  existing_remote_files_modified=False,socket_creation_attempted=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(OUT/'report.json').open('xb').write(raw)
 print(json.dumps(dict(status=result['status'],cases=len(rows),report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
