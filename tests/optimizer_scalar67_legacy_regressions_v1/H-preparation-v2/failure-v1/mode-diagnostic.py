from pathlib import Path
import json,stat,collections
R=Path("/tmp/HeptaTorch-scalar67-legacy-H-v1")
for label,P in [("original_repo",Path("/tmp/HeptaTorch-primary-offline-recovery-v1/repository/tests/optimizer_scalar67_legacy_regressions_v1/prepared-v1/package")),("failed_copy",R/"package")]:
 rows=[{"path":str(p.relative_to(P)),"mode":oct(stat.S_IMODE(p.stat().st_mode)),"bytes":p.stat().st_size,"nlink":p.stat().st_nlink}for p in sorted(P.rglob("*"))if p.is_file()]
 print(json.dumps({"label":label,"files":len(rows),"modes":dict(collections.Counter(x["mode"]for x in rows)),"not0644":[r for r in rows if r["mode"]!="0o644"],"root_mode":oct(stat.S_IMODE(P.stat().st_mode))},sort_keys=True))
