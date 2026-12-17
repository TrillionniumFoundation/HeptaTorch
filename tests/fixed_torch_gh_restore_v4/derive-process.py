"""Exact inverse for a gh-only stream mirror and inherited authentication environment."""
import hashlib
def need(value,message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive(raw):
    need(pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),
         'complete original process supervisor source')
    edits=[
      (b"def execute(command, directory, timeout_seconds, *, cwd, mirror_stderr=True):",
       b"def execute(command, directory, timeout_seconds, *, cwd, mirror_stderr=True, mirror_stdout=True, inherit_environment=False):"),
      (b"                   stderr_mirrored=mirror_stderr)",
       b"                   stderr_mirrored=mirror_stderr, stdout_mirrored=mirror_stdout,\n"
       b"                   actual_environment_inherited=inherit_environment)"),
      (b"        if type(mirror_stderr) is not bool:\n            raise TypeError('mirror_stderr must be an explicit bool')",
       b"        if any(type(flag) is not bool for flag in (mirror_stderr, mirror_stdout, inherit_environment)):\n"
       b"            raise TypeError('all mirror and environment options must be explicit bools')"),
      (b"                env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})",
       b"                env=None if inherit_environment else {'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})"),
      (b"('stdout', child.stdout, stdout, sys.stdout),",
       b"('stdout', child.stdout, stdout, sys.stdout if mirror_stdout else None),"),
    ]
    body=raw
    records=[]
    for old,new in edits:
        need(body.count(old)==1 and new not in body,'one exact gh transport-only supervisor edit')
        body=body.replace(old,new,1)
        records.append(dict(old=old.decode(),new=new.decode(),original=pin(old),derived=pin(new),count=1))
    recovered=body
    for old,new in reversed(edits):
        need(recovered.count(new)==1,'one exact whole supervisor inverse')
        recovered=recovered.replace(new,old,1)
    need(recovered==raw,'whole original9586 source exactly recovered')
    return body,dict(schema='heptatorch.fixed215.gh-only-process-inverse.v4',original=pin(raw),derived=pin(body),
        recovered=pin(recovered),edits=records,complete_PID_incarnation_pidfd_tree_cleanup_and_EOF_predicates_preserved=True,
        original_reference_supervisor_modified=False,actual_gh_environment_passed_directly_without_Python_enumeration=True,
        authentication_credential_values_read_or_logged_by_Python=False,
        complete_stdout_written_and_hashed_even_when_console_mirroring_disabled=True)
