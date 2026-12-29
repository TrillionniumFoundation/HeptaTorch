import contextlib,io,os,sys
class PreparationError(RuntimeError):pass
class SideEffectError(RuntimeError):pass
def need(v,m):
 if not v:raise PreparationError(m)
class NoEffects:
 """A denied attempt fails the test; it is never a successful negative."""
 def __init__(self):
  self.active=False;self.events=[];self.pid=os.getpid();sys.addaudithook(self.audit)
 def audit(self,event,args):
  if not self.active:return
  bad=False
  if event=="open":
   mode=args[1]if len(args)>1 else None;flags=args[2]if len(args)>2 else 0
   bad=(type(mode)is str and any(x in mode for x in"wax+"))or(type(flags)is int and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)))
  elif event.startswith(("subprocess.","os.exec","os.spawn","os.posix_spawn","os.fork","socket.")):bad=True
  elif event in{"os.system","os.mkdir","os.rmdir","os.remove","os.rename","os.link","os.symlink","os.chmod","os.chown","os.utime","os.truncate","os.setxattr","os.removexattr","shutil.copyfile","shutil.copymode","shutil.copystat"}:bad=True
  if bad:
   self.events.append({"event":event,"argument_types":[type(v).__name__ for v in args]})
   raise SideEffectError("write/process attempt: "+event)
 def denied_fd_write(self,*args,**kwargs):
  self.events.append({"event":"direct_fd_write","argument_types":[type(v).__name__ for v in args]})
  raise SideEffectError("direct file-descriptor write during binder")
 def __enter__(self):
  need(not self.active,"no nested guard");self.events=[];self.modules=dict(sys.modules)
  self.saved_os={n:getattr(os,n)for n in("write","writev","pwrite","pwritev","ftruncate","truncate","fsync","fdatasync")if hasattr(os,n)}
  for n in self.saved_os:setattr(os,n,self.denied_fd_write)
  self.stdout=io.StringIO();self.stderr=io.StringIO()
  self.redirect_out=contextlib.redirect_stdout(self.stdout);self.redirect_err=contextlib.redirect_stderr(self.stderr)
  self.redirect_out.__enter__();self.redirect_err.__enter__();self.active=True;return self
 def __exit__(self,*unused):
  self.active=False
  self.redirect_err.__exit__(*unused);self.redirect_out.__exit__(*unused)
  for n,f in self.saved_os.items():setattr(os,n,f)
  for name in list(sys.modules):
   if name not in self.modules:del sys.modules[name]
  for name,value in self.modules.items():sys.modules[name]=value
  need(os.getpid()==self.pid,"same verifier process")
