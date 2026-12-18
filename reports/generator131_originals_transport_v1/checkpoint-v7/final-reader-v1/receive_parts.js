/* Execute only inside functions.exec with the provided tools/store helpers.
 * A caller supplies immutable commit, exact interval pins and an existing fresh
 * local destination. No remote process, credentials, ref update or native test.
 */
return async function receiveParts(options) {
  const C = Function(load("prior-offline-codec-source-v2"))();
  const need = (ok, why) => { if (!ok) throw Error(why); };
  const parse = value => value.structuredContent ?? JSON.parse(value.content[0].text);
  const quote = s => "'" + s.replaceAll("'", "'\\''") + "'";
  need(/^[0-9a-f]{40}$/.test(options.ref), "immutable commit");
  need(/^\/dev\/shm\/[A-Za-z0-9_/.\-]+$/.test(options.output), "explicit local destination");
  need(Array.isArray(options.rows) && options.rows.length > 0, "exact part population");
  const out = [];
  for (const row of options.rows) {
    need(/^(original96|remaining35)$/.test(row.tag) && Number.isSafeInteger(row.index)
      && row.index >= 0 && row.index < 100, "explicit original tag/index");
    need(Number.isSafeInteger(row.bytes) && row.bytes > 0 && row.bytes <= 1048576,
      "complete bounded original interval");
    need(/^[0-9a-f]{40}$/.test(row.git_sha) && /^[0-9a-f]{64}$/.test(row.sha256),
      "complete immutable Git and SHA256 pins");
    const key = options.store_prefix + ":" + row.tag + ":" + row.index;
    need(!load(key + ":terminal"), "never duplicate a completed local receiver");
    const response = await tools.mcp__codex_apps__github_fetch_file({
      repository_full_name: "TrillionniumFoundation/HeptaTorch", ref: options.ref,
      path: row.git_path, encoding: "base64"
    });
    store(key + ":fetch-original", response);
    const content = parse(response);
    need(content.encoding === "base64" && content.sha === row.git_sha
      && !content.git_lfs_pointer, "complete ordinary immutable Git blob");
    const encoded = content.content.replace(/\s+/g, "");
    const raw = C.unb64(encoded);
    need(raw.length === row.bytes && C.sha256(raw) === row.sha256
      && C.gitSha(raw) === row.git_sha, "entire fetched original interval");
    store(key + ":base64", encoded);
    const path = options.output + "/" + row.tag + "-" + String(row.index).padStart(3,"0") + ".bin";
    const command = ["python", "-u", "-I", "-S", "-B",
      "/dev/shm/heptatorch-prior131-local-receiver-c10d-v1/receive_base64.py",
      "--output", path, "--bytes", String(row.bytes), "--encoded-bytes", String(encoded.length),
      "--sha256", row.sha256, "--git-sha", row.git_sha].map(quote).join(" ");
    const initial = await tools.exec_command({cmd:command,tty:true,yield_time_ms:1000,max_output_tokens:1000});
    store(key + ":receiver-start-original", initial);
    need(initial.session_id && initial.output.includes("READY_BASE64_NO_ECHO"), "ready non-echoing receiver");
    const receipts = [];
    let terminal = initial;
    for (let offset = 0; offset < encoded.length; offset += 700000) {
      need(terminal.session_id && terminal.exit_code === undefined, "same live local receiver");
      terminal = await tools.write_stdin({session_id:initial.session_id,
        chars:encoded.slice(offset,offset+700000),yield_time_ms:100,max_output_tokens:2000});
      receipts.push(terminal);store(key + ":receiver-write-originals", receipts);
    }
    while (terminal.session_id && terminal.exit_code === undefined) {
      terminal = await tools.write_stdin({session_id:initial.session_id,chars:"",yield_time_ms:1000,max_output_tokens:2000});
      receipts.push(terminal);store(key + ":receiver-write-originals", receipts);
    }
    need(terminal.exit_code === 0, "receiver clean exit");
    const lines = receipts.map(x=>x.output).join("").split(/\r?\n/).filter(x=>x.trim());
    const complete = JSON.parse(lines[lines.length-1]);
    need(complete.status === "PASS_COMPLETE_DECLARED_GIT_BINARY_BYTES"
      && complete.path === path && complete.bytes === row.bytes
      && complete.sha256 === row.sha256 && complete.git_sha === row.git_sha,
      "full receiver output and exact local interval");
    store(key + ":terminal", {row, complete, terminal, ref:options.ref});
    out.push({...row,path,receiver:complete});store(options.store_prefix + ":completed", out);
    text({status:complete.status,tag:row.tag,index:row.index,offset:row.offset,bytes:row.bytes,sha256:row.sha256});
  }
  return out;
};
