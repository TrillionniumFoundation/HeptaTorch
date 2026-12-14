import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {fileURLToPath} from "node:url";
import {resolve, relative, isAbsolute} from "node:path";
import {isDeepStrictEqual} from "node:util";

const root = fileURLToPath(new URL("../", import.meta.url));
const manifest = JSON.parse(readFileSync(resolve(root, "manifest.json"), "utf8"));
const fail = message => { throw new Error(message); };
const need = (value, message) => { if (!value) fail(message); };
const sha = (algorithm, data) => createHash(algorithm).update(data).digest("hex");
const byPath = new Map(manifest.files.map(row => [row.path, row]));
need(byPath.size === manifest.files.length, "duplicate manifest path");
function pinned(path) {
  const row = byPath.get(path);
  need(row && typeof path === "string", "missing input pin: " + path);
  const absolute = resolve(root, path), rel = relative(root, absolute);
  need(rel && rel !== ".." && !rel.startsWith("../") && !isAbsolute(rel),
       "input outside package");
  const raw = readFileSync(absolute);
  need(raw.length === row.bytes && sha("sha256", raw) === row.sha256,
       "full input identity: " + path);
  const header = Buffer.from("blob " + raw.length + "\0", "utf8");
  need(sha("sha1", Buffer.concat([header, raw])) === row.git_blob_sha1,
       "Git body identity: " + path);
  const text = raw.toString("utf8");
  need(Buffer.from(text, "utf8").equals(raw), "lossless UTF-8: " + path);
  return text;
}
const mapping = JSON.parse(pinned("checks/reproduction-inputs.json"));
const inputs = Object.fromEntries(Object.entries(mapping).map(([key, path]) => [key, pinned(path)]));
const result = new Function(pinned("checks/reproduce.js"))()(inputs);
const expected = JSON.parse(pinned("checks/root-reproduction-result.json"));
need(isDeepStrictEqual(result, expected), "complete root result differs");
process.stdout.write(JSON.stringify(result, null, 2) + "\n");
