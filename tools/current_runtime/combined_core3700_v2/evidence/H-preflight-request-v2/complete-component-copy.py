OLD_MSE=Path(CONFIG["msePackage"])
NEW_MSE=ROOT/"component-MSE3697";NEW_MSE.mkdir()
def stable(path):
 before=path.lstat()
 assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary complete MSE source"
 value=path.read_bytes();after=path.lstat()
 assert len(value)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 return value,before
lock_raw,_=stable(OLD_MSE/"source-lock.json")
assert pin(lock_raw)=={"bytes":3588,"sha256":"7a620c4fd9e016198f3a461da0b7ad95324c7f2ddcf706c8e807721f87babf38"}
wanted={**json.loads(lock_raw)["files"],"source-lock.json":pin(lock_raw)}
old_paths=list(OLD_MSE.rglob("*"))
assert len(wanted)==25 and all(not p.is_symlink() for p in old_paths)
assert {p.relative_to(OLD_MSE).as_posix() for p in old_paths if p.is_file()}==set(wanted)
copied={}
for name,want in sorted(wanted.items()):
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name
 value,before=stable(OLD_MSE/rel);assert pin(value)==want and stat.S_IMODE(before.st_mode)==0o600
 target=NEW_MSE/rel;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb") as out:out.write(value)
 target.chmod(0o644);actual,created=stable(target)
 assert actual==value and stat.S_IMODE(created.st_mode)==0o644
 copied[name]={"bytes":len(value),"sha256":hashlib.sha256(value).hexdigest(),"source_mode":stat.S_IMODE(before.st_mode),"new_mode":stat.S_IMODE(created.st_mode)}
assert {p.relative_to(NEW_MSE).as_posix() for p in NEW_MSE.rglob("*") if p.is_file()}==set(wanted)
for name,want in wanted.items():
 old,before=stable(OLD_MSE/name);new,after=stable(NEW_MSE/name)
 assert old==new and pin(old)==want and stat.S_IMODE(before.st_mode)==0o600 and stat.S_IMODE(after.st_mode)==0o644
save(ROOT/"component-source-copy-admission.json",{"schema":"heptatorch.core3700.complete-MSE-component-copy.v1","status":"PASS_COMPLETE25_BYTES_AND_GIT0644_COPY","source":str(OLD_MSE),"copy":str(NEW_MSE),"source_lock":pin(lock_raw),"files":copied,"original_complete_package_unchanged":True,"all_original_source_bytes_equal":True,"old0600_preserved":True,"new0644_actual":True})
CONFIG["msePackage"]=str(NEW_MSE)
