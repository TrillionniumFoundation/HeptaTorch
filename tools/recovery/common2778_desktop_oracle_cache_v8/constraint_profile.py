"""Explicit standard pip URL constraints from all nine actual P5 dependency records."""
import ast,hashlib,json,re
from pathlib import Path
CENSUS_SHA="8f33c946585f7de082d36a636a1d6c08d16f17eaf4e69ba95a8768e256d82c0c"
INSTALLER_SHA="58d76654b7d61ce69f3b9cbb6971f938edf27d6ef936005a549f7e6f43110326"
def need(x,m):
    if not x:raise ValueError(m)
def constraints(raw):
    need(hashlib.sha256(raw).hexdigest()==CENSUS_SHA,"entire actual P5 resolver census")
    value=json.loads(raw);rows=value["all_report_install_rows"]
    need(len(rows)==10 and len({r["name"].lower() for r in rows})==10,"complete actual P5 population")
    selected=[];lines=["# Explicit actual P5 dependency URL constraints; real pip remains the resolver."]
    for row in rows:
        if row["name"].lower()=="torch":
            need(row["requested"] is True and row["version"]=="2.15.0+cpu","one original requested Torch")
            continue
        d=row["download_info"];url=d["url"];sha=d["archive_info"]["hashes"]["sha256"]
        need(re.fullmatch(r"[A-Za-z0-9_.-]+",row["name"]) is not None and row["requested"] is False,"actual dependency name/requested")
        need(url.startswith("https://files.pythonhosted.org/packages/") and "#" not in url and "?" not in url
          and not any(c.isspace() for c in url) and re.fullmatch(r"[0-9a-f]{64}",sha) is not None,"exact original official dependency URL and hash")
        need(row["actual_wheel"]["identity"]["sha256"]==sha,"complete actual retained whole wheel")
        lines.append(row["name"]+" @ "+url+"#sha256="+sha)
        selected.append(dict(name=row["name"],version=row["version"],url=url,sha256=sha,requested=False))
    need(len(selected)==9,"all nine actual dependencies, no extra requirement")
    return ("\n".join(lines)+"\n").encode(),selected
def check_constraints(raw,census):
    expected,rows=constraints(census)
    need(raw==expected,"complete exact nine-URL constraint bytes, no normalization or substitution")
    return rows
def derive_installer(raw):
    need(len(raw)==14989 and hashlib.sha256(raw).hexdigest()==INSTALLER_SHA,"whole original v6 actual installer")
    before='["--report",str(SOURCE/"build/pytorch-install.json"),lock["oracle"]["wheel"]["url"]]'
    after='["--constraint",str(HERE/"permissions/resolved-dependencies.txt"),"--report",str(SOURCE/"build/pytorch-install.json"),lock["oracle"]["wheel"]["url"]]'
    text=raw.decode();need(text.count(before)==1 and after not in text,"only original Torch invocation site")
    text=text.replace(before,after);need(text.replace(after,before).encode()==raw,"whole actual original installer inverse")
    def defs(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    a,b=defs(raw.decode()),defs(text);need(a.keys()==b.keys() and [n for n in a if a[n]!=b[n]]==["main"],"only explicit actual CLI addition; all process/resource bodies byte identical")
    compile(text,"entire-original-installer-plus-fixed-URL-constraint","exec",dont_inherit=True)
    return text,dict(original_sha256=INSTALLER_SHA,original_bytes=len(raw),
       effective_sha256=hashlib.sha256(text.encode()).hexdigest(),effective_bytes=len(text.encode()),
       changes=[[before,after]],whole_original_installer_inverse=True,changed_functions=["main"],
       actual_cli_adds_standard_constraint_file=True,
       original_pip_and_resolver_code_changed=False,original_eleven_checks_changed=False,
       original_120_600_180_240_deadlines_changed=False,original_resource_guards_changed=False)
