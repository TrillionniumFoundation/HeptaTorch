"""Finite filesystem controls for the additional wrapper census, without a reader."""
import ast,hashlib,json,os,pathlib,stat,tempfile,time,traceback
R=pathlib.Path(__file__).resolve().parent
OUT=R/'population-boundary-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(name,obj):
 b=obj if type(obj) is bytes else (json.dumps(obj,sort_keys=True,indent=2)+'\n').encode()
 (OUT/name).open('xb').write(b)
def checks(root,names):
 population=list(root.rglob('*'));expected_dirs={str(p) for name in names for p in pathlib.Path(name).parents if str(p)!='.'}
 old=all(not p.is_symlink() for p in population) and {p.relative_to(root).as_posix() for p in population if p.is_file()}==set(names) and {p.relative_to(root).as_posix() for p in population if p.is_dir()}==expected_dirs
 strict=all(not p.is_symlink() and (stat.S_ISREG(p.lstat().st_mode) or stat.S_ISDIR(p.lstat().st_mode)) for p in population) and {p.relative_to(root).as_posix() for p in population if p.is_file()}==set(names) and {p.relative_to(root).as_posix() for p in population if p.is_dir()}==expected_dirs
 return dict(old=old,strict=strict,population=[dict(path=p.relative_to(root).as_posix(),mode=p.lstat().st_mode) for p in population])
def main():
 OUT.mkdir();old=(R/'single-bind-v2/execute.py').read_bytes()
 assert pin(old)==dict(bytes=9597,sha256='9f413407f076a6be4a2e6254529964988116a693047b211c377b7de7f6843c1b')
 a=b'all(not p.is_symlink() for p in population)';b=b'all(not p.is_symlink() and (stat.S_ISREG(p.lstat().st_mode) or stat.S_ISDIR(p.lstat().st_mode)) for p in population)'
 assert old.count(a)==1;at=old.index(a);new=old[:at]+b+old[at+len(a):]
 assert new[:at]+a+new[at+len(b):]==old;ast.parse(new)
 save('observed-wrapper.py',old);save('candidate-wrapper.py',new)
 save('whole-inverse.json',dict(before=pin(old),after=pin(new),offset=at,old=a.decode(),new=b.decode(),whole_inverse=True,not_deployed=True))
 cases=[]
 with tempfile.TemporaryDirectory(prefix='noalias-census-control-') as temp:
  root=pathlib.Path(temp);(root/'nested').mkdir();(root/'inputs.json').write_bytes(b'{}\n');(root/'nested/file.py').write_bytes(b'pass\n');names=['inputs.json','nested/file.py']
  def check(label,want_old,want_strict):
   row=checks(root,names);assert (row['old'],row['strict'])==(want_old,want_strict),(label,row);cases.append(dict(label=label,**row))
  check('complete_regular_tree',True,True)
  os.mkfifo(root/'extra-fifo');check('actual_fifo_counterexample',True,False);(root/'extra-fifo').unlink()
  # Original v1 socket creation was denied by this environment; no new socket attempt.
  # The stat type predicate below covers S_IFSOCK without claiming a filesystem socket test.
  (root/'extra-file').write_bytes(b'x');check('unlisted_regular_file',False,False);(root/'extra-file').unlink()
  (root/'extra-directory').mkdir();check('unlisted_directory',False,False);(root/'extra-directory').rmdir()
  (root/'extra-link').symlink_to(root/'inputs.json');check('symlink',False,False);(root/'extra-link').unlink()
  check('original_restored',True,True)
 modes=[stat.S_IFIFO,stat.S_IFSOCK,stat.S_IFBLK,stat.S_IFCHR,stat.S_IFLNK]
 assert all(not(stat.S_ISREG(m) or stat.S_ISDIR(m)) for m in modes)
 save('report.json',dict(status='PASS_FINITE_WRAPPER_POPULATION_REFUSAL_CONTROLS_ONLY',cases=cases,rejected_special_type_bits=modes,
  actual_socket_file_test_executed=False,socket_creation_refusal_retained='../population-controls-execution-v1',old_running_wrapper_modified=False,old_reader_rerun=False,full_binding_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False))
 print(json.dumps(dict(status='PASS_FINITE_WRAPPER_POPULATION_REFUSAL_CONTROLS_ONLY',cases=len(cases),candidate=pin(new)),sort_keys=True))
if __name__=='__main__':main()
