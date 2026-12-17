// Independent actual fixed-wheel C10 boolean states and scope restoration.
#include <c10/core/AutogradState.h>
#include <c10/core/GradMode.h>
#include <c10/core/InferenceMode.h>
#include <c10/core/impl/LocalDispatchKeySet.h>
#include <torch/version.h>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <unistd.h>
namespace fs = std::filesystem;
static_assert(TORCH_VERSION_MAJOR == 2 && TORCH_VERSION_MINOR == 15 && TORCH_VERSION_PATCH == 0);
#ifndef NDEBUG
#error "The actual official release profile is required"
#endif
static uint64_t gets=0,sets=0,grad_scopes=0,forward_scopes=0,explicit_scopes=0;
static uint64_t inner_exceptions=0,outer_exceptions=0;
static constexpr uint64_t error_word=std::numeric_limits<uint64_t>::max();
static bool get(unsigned field) {
    ++gets;
    const auto& state=c10::AutogradState::get_tls_state();
    switch(field) {
    case 0:return state.get_grad_mode();
    case 1:return state.get_inference_mode();
    case 2:return state.get_fw_grad_mode();
    case 3:return state.get_multithreading_enabled();
    case 4:return state.get_view_replay_enabled();
    case 5:return state.get_grad_layout_enforcement_enabled();
    default:throw std::runtime_error("invalid actual C10 field");
    }
}
static void set(unsigned field,bool value) {
    ++sets;
    auto& state=c10::AutogradState::get_tls_state();
    switch(field) {
    case 0:state.set_grad_mode(value);return;
    case 1:state.set_inference_mode(value);return;
    case 2:state.set_fw_grad_mode(value);return;
    case 3:state.set_multithreading_enabled(value);return;
    case 4:state.set_view_replay_enabled(value);return;
    case 5:state.set_grad_layout_enforcement_enabled(value);return;
    default:throw std::runtime_error("invalid actual C10 field");
    }
}
static uint64_t word() {
    uint64_t result=0;
    for(unsigned field=0;field<6;++field)if(get(field))result|=uint64_t(1)<<field;
    return result;
}
static void assign(uint64_t value) {
    if(value>=64)throw std::runtime_error("invalid reference boolean input");
    for(unsigned field=0;field<6;++field)set(field,((value>>field)&1)!=0);
}
struct ExplicitFieldScope {
    unsigned field;bool previous;
    ExplicitFieldScope(unsigned selected,bool value):field(selected),previous(get(selected)){set(field,value);}
    ~ExplicitFieldScope(){set(field,previous);}
};
template<class Body> static uint64_t guarded(unsigned field,bool value,Body body) {
    if(field==0){++grad_scopes;c10::AutoGradMode guard(value);return body();}
    if(field==2){++forward_scopes;c10::AutoFwGradMode guard(value);return body();}
    ++explicit_scopes;ExplicitFieldScope guard(field,value);return body();
}
struct ScopeExit {};
static std::vector<uint64_t> observe(uint64_t operation,uint64_t a,uint64_t b,uint64_t c) {
    if(operation==0)return {word()};
    if(operation==1) {
        if(a>=64||b>=6)return {error_word};
        assign(a);return {uint64_t(get(unsigned(b)))};
    }
    if(operation==2||operation==3) {
        if(a>=64||b>=6||c>=2)return {error_word};
        assign(a);
        if(operation==2){set(unsigned(b),c!=0);return {word()};}
        const auto previous=get(unsigned(b));
        const auto entered=guarded(unsigned(b),c!=0,[]{return word();});
        return {1024+128*b+64*uint64_t(previous)+entered};
    }
    if(operation==4) {
        const auto field=(b/128)%8;
        if(a>=64||b<1024||b>=2048||field>=6)return {error_word};
        const auto previous=((b/64)%2)!=0;
        const auto entered=b%64;
        assign(entered);
        const bool selected=get(unsigned(field));
        set(unsigned(field),previous);
        guarded(unsigned(field),selected,[&]{assign(a);return uint64_t(0);});
        return {word()};
    }
    if(operation==5||operation==6) {
        if(a>=64||b>=6||c>=24)throw std::runtime_error("invalid nested scope request");
        const auto inner=unsigned(c/4);
        const bool outer_enabled=(c%2)!=0,inner_enabled=((c/2)%2)!=0;
        unsigned changed=0;while(changed==b||changed==inner)++changed;
        assign(a);
        std::vector<uint64_t> out(6);out[0]=word();
        try {
            guarded(unsigned(b),outer_enabled,[&]{
                out[1]=word();
                try {
                    guarded(inner,inner_enabled,[&]{
                        out[2]=word();set(changed,true);out[3]=word();
                        if(operation==6)throw ScopeExit{};
                        return uint64_t(0);
                    });
                } catch(const ScopeExit&) {
                    if(operation!=6)throw;
                    ++inner_exceptions;
                }
                out[4]=word();
                if(operation==6)throw ScopeExit{};
                return uint64_t(0);
            });
        } catch(const ScopeExit&) {
            if(operation!=6)throw;
            ++outer_exceptions;
        }
        out[5]=word();return out;
    }
    throw std::runtime_error("unknown complete input operation");
}
static std::string whole(const fs::path& path) {
    std::ifstream in(path,std::ios::binary);
    if(!in)throw std::runtime_error("cannot open input");
    std::string raw((std::istreambuf_iterator<char>(in)),std::istreambuf_iterator<char>());
    if(in.bad())throw std::runtime_error("incomplete input");
    return raw;
}
static void fresh(const fs::path& path,const std::string& raw) {
    if(fs::exists(path))throw std::runtime_error("output exists");
    std::ofstream out(path,std::ios::binary);out.write(raw.data(),std::streamsize(raw.size()));out.close();
    if(!out)throw std::runtime_error("complete output write failed");
}
static uint64_t read_word(const std::string& raw,size_t at) {
    uint64_t value=0;
    for(unsigned k=0;k<8;++k)value|=uint64_t(static_cast<unsigned char>(raw.at(at+k)))<<(8*k);
    return value;
}
static void append_word(std::string& raw,uint64_t value) {
    for(unsigned k=0;k<8;++k)raw.push_back(char((value>>(8*k))&255));
}

static uint64_t inference_scopes=0,inference_inner_exceptions=0,inference_outer_exceptions=0;
static uint64_t inference_keyset_reads=0,inference_keyset_forces=0;
using Triple=std::vector<uint64_t>;
struct CompleteBaseline {
    c10::AutogradState state;
    c10::impl::LocalDispatchKeySet keys;
    CompleteBaseline():state(c10::AutogradState::get_tls_state()),
                       keys(c10::impl::tls_local_dispatch_key_set()){}
    ~CompleteBaseline(){
        c10::AutogradState::set_tls_state(state);
        c10::impl::_force_tls_local_dispatch_key_set(keys);
    }
};
static Triple inference_snapshot() {
    const auto flags=word();
    const auto keys=c10::impl::tls_local_dispatch_key_set();
    ++inference_keyset_reads;
    return {flags,keys.included_.raw_repr(),keys.excluded_.raw_repr()};
}
static void inference_assign(uint64_t flags,uint64_t included,uint64_t excluded) {
    assign(flags);
    c10::impl::PODLocalDispatchKeySet keys{};
    keys.set_included(c10::DispatchKeySet(c10::DispatchKeySet::RAW,included));
    keys.set_excluded(c10::DispatchKeySet(c10::DispatchKeySet::RAW,excluded));
    c10::impl::_force_tls_local_dispatch_key_set(keys);
    ++inference_keyset_forces;
}
template<class Body> static auto inference_guarded(bool enabled,Body body) {
    ++inference_scopes;
    c10::InferenceMode guard(enabled);
    return body();
}
static void append_snapshot(Triple& out) {
    const auto values=inference_snapshot();
    out.insert(out.end(),values.begin(),values.end());
}
static Triple observe_inference(const uint64_t row[8]) {
    const auto op=row[0],a=row[1],b=row[2],c=row[3],d=row[4],e=row[5],f=row[6],g=row[7];
    if(op==7) {
        if(a>=4)return {error_word};
        CompleteBaseline baseline;
        if(a==0)return {c10::DispatchKeySet(c10::DispatchKey::ADInplaceOrView).raw_repr()};
        if(a==1)return {c10::autograd_dispatch_keyset.raw_repr()};
        return inference_guarded(a==2,[]{return Triple{word()};});
    }
    if(op==8) {
        if(b>=2||c>=3||(c==0&&a>=64))return {error_word};
        CompleteBaseline baseline;
        inference_assign(c==0?a:0,c==1?a:0,c==2?a:0);
        return inference_guarded(b!=0,[&]{const auto actual=inference_snapshot();return Triple{actual[c]};});
    }
    if(op==9) {
        if(b>=3||(b==0&&a>=64))return {error_word};
        CompleteBaseline baseline;
        const auto flags=b==0?a:0,included=b==1?a:0,excluded=b==2?a:0;
        inference_assign(flags,included,excluded);
        inference_guarded(true,[&]{
            inference_assign(flags^63,~included,~excluded);
            return 0;
        });
        const auto restored=inference_snapshot();
        return {restored[b]};
    }
    if(op==10) {
        // This is explicitly a wrapper-domain status, never a C10 return code.
        return {(a<64&&b<2&&c<3)?uint64_t(0):error_word};
    }
    if(op==11) {
        if(a>=64||d>=2||e>=3)return {error_word,a,b,c,a,b,c};
        CompleteBaseline baseline;
        inference_assign(a,b,c);
        const auto entered=inference_guarded(d!=0,[]{return inference_snapshot();});
        Triple out{0};out.insert(out.end(),entered.begin(),entered.end());
        append_snapshot(out);return out;
    }
    if(op==12||op==13) {
        if(a>=64||d>=2||e>=2||f>=64)throw std::runtime_error("complete admissible nested InferenceMode input");
        CompleteBaseline baseline;
        inference_assign(a,b,c);
        Triple out;out.reserve(18);append_snapshot(out);
        try {
            inference_guarded(d!=0,[&]{
                append_snapshot(out);
                try {
                    inference_guarded(e!=0,[&]{
                        append_snapshot(out);
                        inference_assign(f,b^g,c^~g);
                        append_snapshot(out);
                        if(op==13)throw ScopeExit{};
                        return 0;
                    });
                } catch(const ScopeExit&) {
                    if(op!=13)throw;
                    ++inference_inner_exceptions;
                }
                append_snapshot(out);
                if(op==13)throw ScopeExit{};
                return 0;
            });
        } catch(const ScopeExit&) {
            if(op!=13)throw;
            ++inference_outer_exceptions;
        }
        append_snapshot(out);return out;
    }
    throw std::runtime_error("unknown complete inference operation");
}
static std::string original_report(const uint64_t operations[14]) {
    std::ostringstream report;
    report<<"{\"schema\":\"heptatorch.autograd-boolean-state.actual-c10.v1\","
          <<"\"pid\":"<<getpid()<<",\"ppid\":"<<getppid()
          <<",\"requests\":272389,\"response_words\":364549,\"actual_Torch_native_executed\":true,"
          <<"\"getters\":"<<gets<<",\"setters\":"<<sets
          <<",\"AutoGradMode_scopes\":"<<grad_scopes<<",\"AutoFwGradMode_scopes\":"<<forward_scopes
          <<",\"explicit_field_restore_scopes\":"<<explicit_scopes
          <<",\"inner_exception_unwinds\":"<<inner_exceptions<<",\"outer_exception_unwinds\":"<<outer_exceptions
          <<",\"operations\":[";
    for(unsigned i=0;i<7;++i){if(i)report<<',';report<<operations[i];}
    report<<"],\"Tensor_consumers_qualified\":false,\"Python_context_managers_qualified\":false}\n";
    return report.str();
}

int main(int argc,char** argv) {
    try {
        if(argc!=5||std::string(argv[1])!="--output"||std::string(argv[3])!="--requests")
            throw std::runtime_error("exact output and request arguments required");
        const auto output=fs::canonical(argv[2]),requested=fs::canonical(argv[4]);
        if(!fs::is_directory(output)||!fs::is_empty(output))throw std::runtime_error("fresh empty output required");
        const auto raw=whole(requested);
        if(raw.size()!=477339ULL*64)throw std::runtime_error("complete request byte population");
        fresh(output/"maps-before.txt",whole("/proc/self/maps"));
        std::string answers;answers.reserve(2055627ULL*8);
        uint64_t operations[14]={},old_gets=0,old_sets=0;
        std::string whole_original_report;
        for(size_t at=0;at<raw.size();at+=64) {
            uint64_t row[8];for(unsigned k=0;k<8;++k)row[k]=read_word(raw,at+8*k);
            const auto op=row[0];const bool original=at<272389ULL*64;
            if(op>13||(original?op>6:op<7)||(op==0&&at!=0)||(at==0&&op!=0))
                throw std::runtime_error("complete operation ordering");
            if(original&&(row[4]||row[5]||row[6]||row[7]))
                throw std::runtime_error("whole original request prefix zero extension");
            ++operations[op];
            const auto result=original?observe(op,row[1],row[2],row[3]):observe_inference(row);
            const auto extent=(op==5||op==6)?6:(op==11?7:(op>=12?18:1));
            if(result.size()!=unsigned(extent))throw std::runtime_error("complete response framing");
            for(const auto value:result)append_word(answers,value);
            if(at+64==272389ULL*64) {
                if(answers.size()!=364549ULL*8||inner_exceptions!=9216||outer_exceptions!=9216)
                    throw std::runtime_error("complete original Boolean observations retained");
                whole_original_report=original_report(operations);
                fresh(output/"answers-original-boolean.bin",answers);
                fresh(output/"report-original-boolean.json",whole_original_report);
                old_gets=gets;old_sets=sets;
            }
        }
        if(answers.size()!=2055627ULL*8||inference_inner_exceptions!=33792||inference_outer_exceptions!=33792)
            throw std::runtime_error("complete independently observed InferenceMode population");
        fresh(output/"answers.bin",answers);
        fresh(output/"maps-after.txt",whole("/proc/self/maps"));
        if(whole(requested)!=raw)throw std::runtime_error("input changed");
        std::ostringstream report;
        report<<"{\"schema\":\"heptatorch.inference-mode-state.actual-c10.v1\","
              <<"\"pid\":"<<getpid()<<",\"ppid\":"<<getppid()
              <<",\"requests\":477339,\"response_words\":2055627,\"actual_Torch_native_executed\":true,"
              <<"\"complete_original_boolean\":"<<whole_original_report
              <<",\"inference_field_getters\":"<<(gets-old_gets)<<",\"inference_field_setters\":"<<(sets-old_sets)
              <<",\"InferenceMode_scopes\":"<<inference_scopes
              <<",\"inference_keyset_reads\":"<<inference_keyset_reads
              <<",\"inference_keyset_forces\":"<<inference_keyset_forces
              <<",\"inference_inner_exception_unwinds\":"<<inference_inner_exceptions
              <<",\"inference_outer_exception_unwinds\":"<<inference_outer_exceptions
              <<",\"operations\":[";
        for(unsigned i=0;i<14;++i){if(i)report<<',';report<<operations[i];}
        report<<"],\"keysets_are_logical_raw_repr\":true,\"arbitrary_RAW_keysets_installed_through_C10_API\":true,"
              <<"\"valid_results_modeled\":false,\"Tensor_or_dispatch_consumers_qualified\":false,"
              <<"\"production_TLS_integration_qualified\":false,\"SafePyObject_semantics_qualified\":false}\n";
        fresh(output/"report.json",report.str());std::cout<<report.str();return 0;
    } catch(const std::exception& error) {
        std::cerr<<error.what()<<'\n';return 1;
    }
}
