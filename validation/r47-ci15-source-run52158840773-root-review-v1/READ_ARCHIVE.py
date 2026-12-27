import hashlib,json,pathlib,stat,sys,types
q=json.loads(sys.argv[1]);p=pathlib.Path(q["root"])/"VERIFY_RECORDS.py"
a=p.stat();b=p.read_bytes();z=p.stat()
assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
assert dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())==q["reader"]
m=types.ModuleType("_ci15_root_complete_reader");m.__file__=str(p)
exec(compile(b,str(p),"exec"),m.__dict__)
result,records=m.verify(q["root"])
assert len(records)==142 and sum(map(len,records.values()))==5260680
result["root_whole_byte_read"]=True
print(json.dumps(result,sort_keys=True))
