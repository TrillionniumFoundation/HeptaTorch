#ifndef _GNU_SOURCE
#define _GNU_SOURCE 1
#endif
#include "heptatorch_public_device_object.h"
#include <dlfcn.h>
#include <gnu/libc-version.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#ifdef __cplusplus
#include <type_traits>
static_assert(sizeof(uint64_t)==8 && sizeof(void*)==8, "actual scalar SysV widths");
#else
_Static_assert(sizeof(uint64_t)==8 && sizeof(void*)==8, "actual scalar SysV widths");
#endif

typedef uint64_t (*function1)(uint64_t);
typedef uint64_t (*function2)(uint64_t,uint64_t);
typedef uint64_t (*function3)(uint64_t,uint64_t,uint64_t);
typedef uint64_t (*function7)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t);

/* Unevaluated declaration checks bind every real dlsym call type to the public header. */
#ifdef __cplusplus
static_assert(std::is_same<decltype(&heptatorch_can_cast), function2>::value, "exact header ABI: heptatorch_can_cast");
static_assert(std::is_same<decltype(&heptatorch_promote_types), function2>::value, "exact header ABI: heptatorch_promote_types");
static_assert(std::is_same<decltype(&heptatorch_dtype_bind), function7>::value, "exact header ABI: heptatorch_dtype_bind");
static_assert(std::is_same<decltype(&heptatorch_dtype_keyword), function2>::value, "exact header ABI: heptatorch_dtype_keyword");
static_assert(std::is_same<decltype(&heptatorch_dtype_finish), function3>::value, "exact header ABI: heptatorch_dtype_finish");
static_assert(std::is_same<decltype(&heptatorch_native_can_cast), function2>::value, "exact header ABI: heptatorch_native_can_cast");
static_assert(std::is_same<decltype(&heptatorch_native_promote_types), function2>::value, "exact header ABI: heptatorch_native_promote_types");
static_assert(std::is_same<decltype(&heptatorch_dtype_property), function3>::value, "exact header ABI: heptatorch_dtype_property");
static_assert(std::is_same<decltype(&heptatorch_device_parse_step), function2>::value, "exact header ABI: heptatorch_device_parse_step");
static_assert(std::is_same<decltype(&heptatorch_device_parse_finish), function1>::value, "exact header ABI: heptatorch_device_parse_finish");
static_assert(std::is_same<decltype(&heptatorch_device_from_parts), function3>::value, "exact header ABI: heptatorch_device_from_parts");
static_assert(std::is_same<decltype(&heptatorch_device_explicit_index), function3>::value, "exact header ABI: heptatorch_device_explicit_index");
static_assert(std::is_same<decltype(&heptatorch_device_property), function2>::value, "exact header ABI: heptatorch_device_property");
static_assert(std::is_same<decltype(&heptatorch_device_format_byte), function3>::value, "exact header ABI: heptatorch_device_format_byte");
static_assert(std::is_same<decltype(&heptatorch_device_compare), function3>::value, "exact header ABI: heptatorch_device_compare");
static_assert(std::is_same<decltype(&heptatorch_device_registration), function2>::value, "exact header ABI: heptatorch_device_registration");
#else
_Static_assert(_Generic(&heptatorch_can_cast, function2: 1, default: 0), "exact header ABI: heptatorch_can_cast");
_Static_assert(_Generic(&heptatorch_promote_types, function2: 1, default: 0), "exact header ABI: heptatorch_promote_types");
_Static_assert(_Generic(&heptatorch_dtype_bind, function7: 1, default: 0), "exact header ABI: heptatorch_dtype_bind");
_Static_assert(_Generic(&heptatorch_dtype_keyword, function2: 1, default: 0), "exact header ABI: heptatorch_dtype_keyword");
_Static_assert(_Generic(&heptatorch_dtype_finish, function3: 1, default: 0), "exact header ABI: heptatorch_dtype_finish");
_Static_assert(_Generic(&heptatorch_native_can_cast, function2: 1, default: 0), "exact header ABI: heptatorch_native_can_cast");
_Static_assert(_Generic(&heptatorch_native_promote_types, function2: 1, default: 0), "exact header ABI: heptatorch_native_promote_types");
_Static_assert(_Generic(&heptatorch_dtype_property, function3: 1, default: 0), "exact header ABI: heptatorch_dtype_property");
_Static_assert(_Generic(&heptatorch_device_parse_step, function2: 1, default: 0), "exact header ABI: heptatorch_device_parse_step");
_Static_assert(_Generic(&heptatorch_device_parse_finish, function1: 1, default: 0), "exact header ABI: heptatorch_device_parse_finish");
_Static_assert(_Generic(&heptatorch_device_from_parts, function3: 1, default: 0), "exact header ABI: heptatorch_device_from_parts");
_Static_assert(_Generic(&heptatorch_device_explicit_index, function3: 1, default: 0), "exact header ABI: heptatorch_device_explicit_index");
_Static_assert(_Generic(&heptatorch_device_property, function2: 1, default: 0), "exact header ABI: heptatorch_device_property");
_Static_assert(_Generic(&heptatorch_device_format_byte, function3: 1, default: 0), "exact header ABI: heptatorch_device_format_byte");
_Static_assert(_Generic(&heptatorch_device_compare, function3: 1, default: 0), "exact header ABI: heptatorch_device_compare");
_Static_assert(_Generic(&heptatorch_device_registration, function2: 1, default: 0), "exact header ABI: heptatorch_device_registration");
#endif

static const char *names[16] = {"heptatorch_can_cast","heptatorch_promote_types",
    "heptatorch_dtype_bind","heptatorch_dtype_keyword","heptatorch_dtype_finish",
    "heptatorch_native_can_cast","heptatorch_native_promote_types","heptatorch_dtype_property",
    "heptatorch_device_parse_step","heptatorch_device_parse_finish",
    "heptatorch_device_from_parts","heptatorch_device_explicit_index",
    "heptatorch_device_property","heptatorch_device_format_byte","heptatorch_device_compare",
    "heptatorch_device_registration"};
static const unsigned arities[16] = {2,2,7,2,3,2,2,3,2,1,3,3,2,3,3,2};
/* Parser steps retain opaque actual state. Only a final observed C10 result is compared. */
static const uint64_t CHAIN=UINT64_C(1)<<63,OPAQUE=UINT64_C(1)<<62;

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
        memcmp(raw,"HIADOB01",8)) return -1;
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
    if (fprintf(report,"{\"schema\":\"heptatorch.public-device-object.actual-dlopen.v1\","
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
        void *symbols[16]={NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL};
        Dl_info info[16]={{0}};
        for (unsigned i=0;i<16;++i) {
            dlerror();
            symbols[i]=dlsym(handle,names[i]);
            if (!symbols[i] || dlerror()!=NULL) return fail("whole sixteen-symbol lookup");
            if (!dladdr(symbols[i],&info[i]) || !info[i].dli_fname || !info[i].dli_sname ||
                strcmp(info[i].dli_fname,library) || strcmp(info[i].dli_sname,names[i]) ||
                info[i].dli_saddr!=symbols[i] || (i && info[i].dli_fbase!=info[0].dli_fbase))
                return fail("every complete actual function origin");
        }
        function2 can_cast=NULL,promote_types=NULL,keyword=NULL;
        function2 native_can_cast=NULL,native_promote_types=NULL;
        function7 bind=NULL;
        function3 finish=NULL,property=NULL;
        function2 parse_step=NULL,device_property=NULL,registration=NULL;
        function1 parse_finish=NULL;
        function3 from_parts=NULL,explicit_index=NULL,format_byte=NULL,compare=NULL;
        if (sizeof(can_cast)!=sizeof(symbols[0]) || sizeof(promote_types)!=sizeof(symbols[1]) ||
            sizeof(bind)!=sizeof(symbols[2]) || sizeof(keyword)!=sizeof(symbols[3]) ||
            sizeof(finish)!=sizeof(symbols[4]) || sizeof(native_can_cast)!=sizeof(symbols[5]) ||
            sizeof(native_promote_types)!=sizeof(symbols[6]) || sizeof(property)!=sizeof(symbols[7]) ||
            sizeof(parse_step)!=sizeof(symbols[8]) || sizeof(parse_finish)!=sizeof(symbols[9]) ||
            sizeof(from_parts)!=sizeof(symbols[10]) || sizeof(explicit_index)!=sizeof(symbols[11]) ||
            sizeof(device_property)!=sizeof(symbols[12]) || sizeof(format_byte)!=sizeof(symbols[13]) ||
            sizeof(compare)!=sizeof(symbols[14]) || sizeof(registration)!=sizeof(symbols[15]))
            return fail("sixteen real typed function pointer widths");
        memcpy(&can_cast,&symbols[0],sizeof(can_cast));
        memcpy(&promote_types,&symbols[1],sizeof(promote_types));
        memcpy(&bind,&symbols[2],sizeof(bind));
        memcpy(&keyword,&symbols[3],sizeof(keyword));
        memcpy(&finish,&symbols[4],sizeof(finish));
        memcpy(&native_can_cast,&symbols[5],sizeof(native_can_cast));
        memcpy(&native_promote_types,&symbols[6],sizeof(native_promote_types));
        memcpy(&property,&symbols[7],sizeof(property));
        memcpy(&parse_step,&symbols[8],sizeof(parse_step));
        memcpy(&parse_finish,&symbols[9],sizeof(parse_finish));
        memcpy(&from_parts,&symbols[10],sizeof(from_parts));
        memcpy(&explicit_index,&symbols[11],sizeof(explicit_index));
        memcpy(&device_property,&symbols[12],sizeof(device_property));
        memcpy(&format_byte,&symbols[13],sizeof(format_byte));
        memcpy(&compare,&symbols[14],sizeof(compare));
        memcpy(&registration,&symbols[15],sizeof(registration));
        dlerror();
        void *missing=dlsym(handle,"__heptatorch_missing_dtype_argument__");
        const char *missing_error=dlerror();
        if (missing || !missing_error) return fail("actual missing symbol refusal");
        int mapped=record_maps(directory,phase,"loaded",library);
        if (mapped<=0) return fail("actual complete library mapping");
        uint64_t chain_state=0;
        unsigned active_chain=0;
        for (uint64_t index=0;index<count;++index) {
            unsigned char raw[72];
            uint64_t row[9],actual;
            if (fread(raw,1,sizeof(raw),source)!=sizeof(raw)) return fail("complete fixture row");
            for (unsigned j=0;j<9;++j) row[j]=word(raw+j*8);
            uint64_t symbol=row[0]&~(CHAIN|OPAQUE),first_argument=row[1];
            unsigned chained=(row[0]&CHAIN)!=0,opaque=(row[0]&OPAQUE)!=0;
            if (symbol>=16) return fail("sixteen symbol indices and no unknown flags");
            for (unsigned j=arities[(unsigned)symbol];j<7;++j)
                if (row[j+1]) return fail("zero unused scalar argument words");
            if (opaque) {
                if (symbol!=8 || row[8] || row[1] || row[2]>255)
                    return fail("opaque parser byte with zero expected and state placeholders");
                if (chained) {
                    if (!active_chain) return fail("parser continuation requires an actual prior step");
                    first_argument=chain_state;
                } else {
                    if (active_chain) return fail("no unfinished parser may be replaced");
                    first_argument=0;
                }
            } else if (chained) {
                if (symbol!=9 || !active_chain || row[1])
                    return fail("only parser finish may consume the final actual opaque state");
                first_argument=chain_state;
            } else if (active_chain) {
                return fail("no unrelated call may interleave an active parser chain");
            }
            switch (symbol) {
                case 0: actual=can_cast(row[1],row[2]); break;
                case 1: actual=promote_types(row[1],row[2]); break;
                case 2: actual=bind(row[1],row[2],row[3],row[4],row[5],row[6],row[7]); break;
                case 3: actual=keyword(row[1],row[2]); break;
                case 4: actual=finish(row[1],row[2],row[3]); break;
                case 5: actual=native_can_cast(row[1],row[2]); break;
                case 6: actual=native_promote_types(row[1],row[2]); break;
                case 7: actual=property(row[1],row[2],row[3]); break;
                case 8: actual=parse_step(first_argument,row[2]); break;
                case 9: actual=parse_finish(first_argument); break;
                case 10: actual=from_parts(row[1],row[2],row[3]); break;
                case 11: actual=explicit_index(row[1],row[2],row[3]); break;
                case 12: actual=device_property(row[1],row[2]); break;
                case 13: actual=format_byte(row[1],row[2],row[3]); break;
                case 14: actual=compare(row[1],row[2],row[3]); break;
                case 15: actual=registration(row[1],row[2]); break;
                default: return fail("unreachable symbol");
            }
            if (emit(phase,index,actual)) return fail("entire actual raw result");
            if (opaque) {
                chain_state=actual;
                active_chain=1;
            } else {
                if (actual!=row[8]) {
                    fprintf(stderr,"native argument mismatch: phase=%u index=%" PRIu64
                        " symbol=%" PRIu64 " expected=%" PRIu64 " actual=%" PRIu64 "\n",
                        phase,index,row[0],row[8],actual);
                    return 81;
                }
                if (chained) {
                    chain_state=0;
                    active_chain=0;
                }
            }
        }
        if (active_chain) return fail("complete parser chain must finish before fixture EOF");
        if (fgetc(source)!=EOF || ferror(source)) return fail("exact complete fixture EOF");
        if (fprintf(report,"%s{\"phase\":%u,\"base\":%" PRIu64 ",\"symbols\":[",
                    phase?",":"",phase,(uint64_t)(uintptr_t)info[0].dli_fbase)<0)
            return fail("phase header");
        for (unsigned i=0;i<16;++i)
            if (fprintf(report,"%s{\"name\":\"%s\",\"address\":%" PRIu64 "}",i?",":"",names[i],
                        (uint64_t)(uintptr_t)symbols[i])<0) return fail("symbol report");
        if (fprintf(report,"],\"mapped_lines\":%d,\"calls\":%" PRIu64
                    ",\"missing_symbol_refused\":true}",mapped,count)<0) return fail("phase report");
        can_cast=NULL;promote_types=NULL;keyword=NULL;bind=NULL;finish=NULL;
        native_can_cast=NULL;native_promote_types=NULL;property=NULL;
        parse_step=NULL;parse_finish=NULL;from_parts=NULL;explicit_index=NULL;
        device_property=NULL;format_byte=NULL;compare=NULL;registration=NULL;
        for (unsigned i=0;i<16;++i) symbols[i]=NULL;
        if (dlclose(handle)!=0) return fail("dlclose");
        if (record_maps(directory,phase,"after",library)!=0) return fail("every mapping released");
    }
    if (fprintf(report,"],\"actual_dlopen_calls\":2,\"actual_dlclose_calls\":2,"
        "\"actual_dlsym_export_calls\":32,\"actual_scalar_calls\":%" PRIu64 "}\n",
        previous_count*2)<0 || fflush(report)!=0 || fflush(stdout)!=0)
        return fail("complete report and raw stream");
    if (fclose(report)!=0 || fclose(source)!=0) return fail("complete file lifetime");
    return 0;
}
