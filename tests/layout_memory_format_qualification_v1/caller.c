#ifndef _GNU_SOURCE
#define _GNU_SOURCE 1
#endif
#include "heptatorch_layout_memory_format_value.h"
#include <dlfcn.h>
#include <gnu/libc-version.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#ifdef __cplusplus
static_assert(sizeof(uint64_t)==8 && sizeof(void*)==8, "actual scalar SysV widths");
#else
_Static_assert(sizeof(uint64_t)==8 && sizeof(void*)==8, "actual scalar SysV widths");
#endif

typedef uint64_t (*function2)(uint64_t,uint64_t);
typedef uint64_t (*function3)(uint64_t,uint64_t,uint64_t);
typedef uint64_t (*function7)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t);
static const char *names[11] = {"heptatorch_can_cast","heptatorch_promote_types",
    "heptatorch_dtype_bind","heptatorch_dtype_keyword","heptatorch_dtype_finish",
    "heptatorch_native_can_cast","heptatorch_native_promote_types","heptatorch_dtype_property",
    "heptatorch_dtype_object","heptatorch_layout_value","heptatorch_memory_format_value"};
static const unsigned arities[11] = {2,2,7,2,3,2,2,3,3,3,3};

static int fail(const char *label) {
    const char *error=dlerror();
    fprintf(stderr,"public dtype native argument probe: %s%s%s\n",label,error?": ":"",error?error:"");
    return 92;
}
static uint64_t word(const unsigned char *raw) {
    uint64_t value=0;
    for (unsigned i=0;i<8;++i) value|=(uint64_t)raw[i]<<(8*i);
    return value;
}
static int emit(unsigned phase,uint64_t index,uint64_t value) {
    unsigned char raw[24];
    const uint64_t fields[3]={(uint64_t)phase,index,value};
    for (unsigned j=0;j<3;++j)
        for (unsigned i=0;i<8;++i) raw[j*8+i]=(unsigned char)(fields[j]>>(i*8));
    return fwrite(raw,1,sizeof(raw),stdout)==sizeof(raw) ? 0 : -1;
}
static int record_maps(const char *directory,unsigned phase,const char *when,const char *library) {
    char target[4096],line[8192];
    int length=snprintf(target,sizeof(target),"%s/maps-%u-%s.txt",directory,phase,when);
    if (length<=0 || (size_t)length>=sizeof(target)) return -1;
    FILE *source=fopen("/proc/self/maps","r"),*output=fopen(target,"wx");
    if (!source || !output) {
        if (source) fclose(source);
        if (output) fclose(output);
        return -1;
    }
    int found=0,ok=1;
    while (fgets(line,sizeof(line),source)) {
        if (!strchr(line,'\n')) { ok=0; break; }
        if (strstr(line,library)) ++found;
        if (fputs(line,output)==EOF) { ok=0; break; }
    }
    if (ferror(source) || fflush(output)!=0) ok=0;
    if (fclose(source)!=0) ok=0;
    if (fclose(output)!=0) ok=0;
    return ok?found:-1;
}
static int header(FILE *source,uint64_t *count) {
    unsigned char raw[16];
    if (fseek(source,0,SEEK_SET) || fread(raw,1,sizeof(raw),source)!=sizeof(raw) ||
        memcmp(raw,"HIALMF01",8)) return -1;
    *count=word(raw+8);
    return *count>0 && *count<=1000000 ? 0 : -1;
}
int main(int argc,char **argv) {
    if (argc!=4) return 64;
    const char *library=argv[1],*fixture=argv[2],*directory=argv[3];
    const char *safe="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_./-";
    for (unsigned i=1;i<4;++i)
        if (argv[i][0]!='/' || strspn(argv[i],safe)!=strlen(argv[i])) return 64;
    FILE *source=fopen(fixture,"rb");
    if (!source) return fail("full fixture");
    char path[4096];
    int length=snprintf(path,sizeof(path),"%s/loader.json",directory);
    if (length<=0 || (size_t)length>=sizeof(path)) return 64;
    FILE *report=fopen(path,"wx");
    if (!report) return fail("fresh loader report");
    if (fprintf(report,"{\"schema\":\"heptatorch.layout-memory-format.actual-dlopen.v1\","
        "\"library\":\"%s\",\"fixture\":\"%s\",\"glibc\":\"%s\",\"phases\":[",
        library,fixture,gnu_get_libc_version())<0) return fail("loader header");
    uint64_t previous_count=0;
    for (unsigned phase=0;phase<2;++phase) {
        uint64_t count;
        if (header(source,&count) || (phase && count!=previous_count)) return fail("whole fixture header");
        previous_count=count;
        if (record_maps(directory,phase,"before",library)!=0) return fail("prior mapping absent");
        dlerror();
        void *handle=dlopen(library,RTLD_LOCAL|RTLD_NOW);
        if (!handle) return fail("actual HIA-only library");
        void *symbols[11]={NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL};
        Dl_info info[11]={{0}};
        for (unsigned i=0;i<11;++i) {
            dlerror();
            symbols[i]=dlsym(handle,names[i]);
            if (!symbols[i] || dlerror()!=NULL) return fail("whole eleven-symbol lookup");
            if (!dladdr(symbols[i],&info[i]) || !info[i].dli_fname || !info[i].dli_sname ||
                strcmp(info[i].dli_fname,library) || strcmp(info[i].dli_sname,names[i]) ||
                info[i].dli_saddr!=symbols[i] || (i && info[i].dli_fbase!=info[0].dli_fbase))
                return fail("every complete actual function origin");
        }
        function2 can_cast=NULL,promote_types=NULL,keyword=NULL;
        function2 native_can_cast=NULL,native_promote_types=NULL;
        function7 bind=NULL;
        function3 finish=NULL,property=NULL,object_metadata=NULL,layout_metadata=NULL,memory_metadata=NULL;
        if (sizeof(can_cast)!=sizeof(symbols[0]) || sizeof(promote_types)!=sizeof(symbols[1]) ||
            sizeof(bind)!=sizeof(symbols[2]) || sizeof(keyword)!=sizeof(symbols[3]) ||
            sizeof(finish)!=sizeof(symbols[4]) || sizeof(native_can_cast)!=sizeof(symbols[5]) ||
            sizeof(native_promote_types)!=sizeof(symbols[6]) || sizeof(property)!=sizeof(symbols[7]) ||
            sizeof(object_metadata)!=sizeof(symbols[8]) || sizeof(layout_metadata)!=sizeof(symbols[9]) ||
            sizeof(memory_metadata)!=sizeof(symbols[10]))
            return fail("eleven real typed function pointer widths");
        memcpy(&can_cast,&symbols[0],sizeof(can_cast));
        memcpy(&promote_types,&symbols[1],sizeof(promote_types));
        memcpy(&bind,&symbols[2],sizeof(bind));
        memcpy(&keyword,&symbols[3],sizeof(keyword));
        memcpy(&finish,&symbols[4],sizeof(finish));
        memcpy(&native_can_cast,&symbols[5],sizeof(native_can_cast));
        memcpy(&native_promote_types,&symbols[6],sizeof(native_promote_types));
        memcpy(&property,&symbols[7],sizeof(property));
        memcpy(&object_metadata,&symbols[8],sizeof(object_metadata));
        memcpy(&layout_metadata,&symbols[9],sizeof(layout_metadata));
        memcpy(&memory_metadata,&symbols[10],sizeof(memory_metadata));
        dlerror();
        void *missing=dlsym(handle,"__heptatorch_missing_dtype_argument__");
        const char *missing_error=dlerror();
        if (missing || !missing_error) return fail("actual missing symbol refusal");
        int mapped=record_maps(directory,phase,"loaded",library);
        if (mapped<=0) return fail("actual complete library mapping");
        for (uint64_t index=0;index<count;++index) {
            unsigned char raw[72];
            uint64_t row[9],actual;
            if (fread(raw,1,sizeof(raw),source)!=sizeof(raw)) return fail("complete fixture row");
            for (unsigned j=0;j<9;++j) row[j]=word(raw+j*8);
            if (row[0]>10) return fail("eleven symbol indices");
            for (unsigned j=arities[(unsigned)row[0]];j<7;++j)
                if (row[j+1]) return fail("zero unused scalar argument words");
            switch (row[0]) {
                case 0: actual=can_cast(row[1],row[2]); break;
                case 1: actual=promote_types(row[1],row[2]); break;
                case 2: actual=bind(row[1],row[2],row[3],row[4],row[5],row[6],row[7]); break;
                case 3: actual=keyword(row[1],row[2]); break;
                case 4: actual=finish(row[1],row[2],row[3]); break;
                case 5: actual=native_can_cast(row[1],row[2]); break;
                case 6: actual=native_promote_types(row[1],row[2]); break;
                case 7: actual=property(row[1],row[2],row[3]); break;
                case 8: actual=object_metadata(row[1],row[2],row[3]); break;
                case 9: actual=layout_metadata(row[1],row[2],row[3]); break;
                case 10: actual=memory_metadata(row[1],row[2],row[3]); break;
                default: return fail("unreachable symbol");
            }
            if (emit(phase,index,actual)) return fail("entire actual raw result");
            if (actual!=row[8]) {
                fprintf(stderr,"native argument mismatch: phase=%u index=%" PRIu64
                    " symbol=%" PRIu64 " expected=%" PRIu64 " actual=%" PRIu64 "\n",
                    phase,index,row[0],row[8],actual);
                return 81;
            }
        }
        if (fgetc(source)!=EOF || ferror(source)) return fail("exact complete fixture EOF");
        if (fprintf(report,"%s{\"phase\":%u,\"base\":%" PRIu64 ",\"symbols\":[",
                    phase?",":"",phase,(uint64_t)(uintptr_t)info[0].dli_fbase)<0)
            return fail("phase header");
        for (unsigned i=0;i<11;++i)
            if (fprintf(report,"%s{\"name\":\"%s\",\"address\":%" PRIu64 "}",i?",":"",names[i],
                        (uint64_t)(uintptr_t)symbols[i])<0) return fail("symbol report");
        if (fprintf(report,"],\"mapped_lines\":%d,\"calls\":%" PRIu64
                    ",\"missing_symbol_refused\":true}",mapped,count)<0) return fail("phase report");
        can_cast=NULL;promote_types=NULL;keyword=NULL;bind=NULL;finish=NULL;
        native_can_cast=NULL;native_promote_types=NULL;property=NULL;object_metadata=NULL;
        layout_metadata=NULL;memory_metadata=NULL;
        for (unsigned i=0;i<11;++i) symbols[i]=NULL;
        if (dlclose(handle)!=0) return fail("dlclose");
        if (record_maps(directory,phase,"after",library)!=0) return fail("every mapping released");
    }
    if (fprintf(report,"],\"actual_dlopen_calls\":2,\"actual_dlclose_calls\":2,"
        "\"actual_dlsym_export_calls\":22,\"actual_scalar_calls\":%" PRIu64 "}\n",
        previous_count*2)<0 || fflush(report)!=0 || fflush(stdout)!=0)
        return fail("complete report and raw stream");
    if (fclose(report)!=0 || fclose(source)!=0) return fail("complete file lifetime");
    return 0;
}
