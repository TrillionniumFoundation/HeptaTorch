import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {resolve} from "node:path";

const repository=resolve(process.argv[2]??".");
function read(path,expected){
  const raw=readFileSync(resolve(repository,path));
  const got={bytes:raw.length,sha256:createHash("sha256").update(raw).digest("hex")};
  if(got.bytes!==expected.bytes||got.sha256!==expected.sha256)throw new Error("whole fixed source/input identity: "+path);
  return raw.toString("utf8");
}
const source=read("tools/scoped_legacy_session_model_v1/source_semantics.js",{"bytes":11282,"sha256":"74534b8fbd69a34efed559ff57a9ffef219a6652e35ec0d7f31aa9d5640dbea8"});
const gateways=read("tools/current_runtime/scoped_legacy_session_v1/gateways.hepta",{"bytes":9872,"sha256":"17849e67b49d189b8a7a192153d5b34cf9bdaae01e40a4288f80cd1d847a7450"});
const frames=JSON.parse(read("reports/scoped_legacy_session_v1/model-original-complete-frames.json",{"bytes":14104,"sha256":"3c822fe795eaff21babf09cb71b8f7d28602e63cb738a190869e43700383a09c"}));
const check=new Function(source+"\nreturn check;")();
process.stdout.write(JSON.stringify(check(gateways,frames),null,2)+"\n");
