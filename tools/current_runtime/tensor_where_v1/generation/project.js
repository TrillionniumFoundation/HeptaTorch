function(parentProject,cfg,body) {
 const defs=[...parentProject.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];
 const names=["need","sha","read","functions","module"],helpers={};
 for(const n of names){const i=defs.findIndex(x=>x[1]===n);if(i<0)throw Error(n);helpers[n]=parentProject.slice(defs[i].index,i+1<defs.length?defs[i+1].index:parentProject.length);}
 const prefix='#!/usr/bin/env python3\n"""Inactive same-dtype where162 source over the unchanged full masked_scatter1475 verifier."""\nfrom pathlib import Path\nimport hashlib,json,re,stat,types\nHERE=Path(__file__).resolve().parent\nCONFIG=json.loads(r\'\'\''+JSON.stringify(cfg)+'\'\'\')\nPARENT=Path(CONFIG["parent_source_path"]);PARENT_DIRECTORY=Path(CONFIG["parent_directory"])\nPATTERN=re.compile(rb"^fn (\\w+)\\([^\\n]*\\n[\\s\\S]*?^end\\n",re.M)\n';
 return prefix+names.map(n=>helpers[n]).join("")+"\n"+body;
}