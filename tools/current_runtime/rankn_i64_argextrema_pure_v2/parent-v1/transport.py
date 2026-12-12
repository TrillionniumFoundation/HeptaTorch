"""Exact observed H atomic-write metadata, separate from native records.

This module does not open a provider runtime sidecar as a content file. Its
single recorded empty directory entry is checked using stable lstat facts.
The caller must first validate the complete actual H authority and native report.
Every actual native artifact remains subject to full content/SHA replay.
"""
import hashlib,stat
from pathlib import Path
EMPTY=hashlib.sha256(b"").hexdigest()
NAME=".hepta-lock-d3f3f808500ad7c4d640c68d"
AUTHORITY="actual-authority-raw-v1.json"
def need(ok,message):
    if not ok:raise AssertionError(message)
def bind(root,authority,manifest,native_job,native_report_sha,authority_sha,native_names):
    root=Path(root).absolute();authority=Path(authority).absolute()
    need(type(manifest)is dict and manifest["schema"]=="heptatorch.dims152.exact-H-transport-metadata.v1",
         "exact original H transport manifest")
    need(manifest["native_job_id"]==native_job and manifest["native_report_sha256"]==native_report_sha
         and manifest["authority_sha256"]==authority_sha and manifest["authority_relative_path"]==AUTHORITY,
         "transport metadata bound to actual native job/report/authority")
    need(authority.parent==root and authority.name==AUTHORITY,"exact authority location for this recorded transport")
    row=manifest["directory_entry"]
    need(type(row)is dict and set(row)=={"path","bytes","sha256","mode","regular","single_link"}
         and row["path"]==NAME and row["path"]==".hepta-lock-"+hashlib.sha256(authority.name.encode()).hexdigest()[:24]
         and type(row["bytes"])is int and row["bytes"]==0 and row["sha256"]==EMPTY
         and type(row["mode"])is int and row["mode"]==0o600
         and row["regular"]is True and row["single_link"]is True,
         "only exact observed empty H metadata entry permitted")
    need(NAME not in native_names and AUTHORITY not in native_names,
         "out-of-band H metadata never changes original native census")
    path=root/NAME;s=path.lstat()
    need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size==0
         and stat.S_IMODE(s.st_mode)==0o600,"exact empty single-link provider metadata inode")
    result=dict(path=NAME,bytes=0,sha256=EMPTY,mode=0o600,
                role="H authority atomic-write metadata, not a native record",
                content_opened=False,empty_content_proven_by_zero_size=True)
    identity=(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    return result,identity
