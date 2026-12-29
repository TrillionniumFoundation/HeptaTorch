function exactPublishedCheckerBody(file,B){
 const p=B.pin(file),expectedFile={bytes:6763,sha256:"9ce8799527c29be751b1a11c87fda6c38026e2d6d0e007e8b7af99618046469c"},expectedBody={bytes:6762,sha256:"b8249f32728896cb983f5d21a1d8659893fa0af082a3c34bc470a14012e9c26f"};
 if(p.bytes!==expectedFile.bytes||p.sha256!==expectedFile.sha256||!file.endsWith("\n"))throw Error("exact published checker file identity");
 const body=file.slice(0,-1),q=B.pin(body);
 if(q.bytes!==expectedBody.bytes||q.sha256!==expectedBody.sha256||body+"\n"!==file)throw Error("exact single-LF checker envelope");
 return body;
}
