function reviewOriginal94OwnerMetadata(s,label,final,need,eq){
 need(s&&Array.isArray(s.counts)&&s.counts.length===8&&s.slots===64&&s.pool===524288&&s.owner_bytes===699024,"exact complete Owner metadata layout "+label);
 need(Array.isArray(s.descriptor_page_holds)&&s.descriptor_page_holds.length===256&&Array.isArray(s.descriptor_page_pointers)&&s.descriptor_page_pointers.length===256,"all descriptor page vectors "+label);
 need(Object.keys(s.complete_descriptor_words).length===s.allocated_descriptor_count,"all allocated descriptor word records "+label);
 for(const row of Object.values(s.complete_descriptor_words))need(Array.isArray(row)&&row.length===84,"all84 descriptor words "+label);
 for(let j=1;j<=8;j++){
  const live=s.all_eight_live_rows[String(j)],table=s.all_eight_table_rows[String(j)];
  need(live&&Array.isArray(table)&&table.length===64&&Object.keys(live).length===s.counts[j-1],"all eight live/table/count populations "+label);
  for(const row of table)need(Array.isArray(row)&&row.length===8,"all eight words per complete Owner table row "+label);
  for(const row of Object.values(live))need(table.some(t=>eq(t,row)),"each reported live row belongs to full table "+label);
 }
 const pages=Object.keys(s.pages);
 for(const key of pages){
  const page=s.pages[key],n=Number(key);
  need(Number.isInteger(n)&&n>=0&&n<256&&eq(s.descriptor_page_pointers[n],page.relative_pointer)&&s.descriptor_page_holds[n]===page.hold_token,"page vectors bind complete page record "+label);
  need(eq(s.all_eight_live_rows["2"][String(page.storage_token)],page.storage_row)&&eq(s.all_eight_live_rows["6"][String(page.hold_token)],page.hold_row),"whole page storage/hold records "+label);
 }
 if(final)need(eq(s.counts,[0,pages.length,0,0,0,pages.length,0,0]),"user tensor/graph handles released; descriptor allocator pages retained "+label);
}