// Independent actual fixed-wheel C10 boolean states and scope restoration.
#include <c10/core/AutogradState.h>
#include <c10/core/GradMode.h>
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
int main(int argc,char** argv) {
    try {
        if(argc!=5||std::string(argv[1])!="--output"||std::string(argv[3])!="--requests")
            throw std::runtime_error("exact output and request arguments required");
        const auto output=fs::canonical(argv[2]),requested=fs::canonical(argv[4]);
        if(!fs::is_directory(output)||!fs::is_empty(output))throw std::runtime_error("fresh empty output required");
        const auto raw=whole(requested);
        if(raw.size()!=272389ULL*32)throw std::runtime_error("complete request byte population");
        fresh(output/"maps-before.txt",whole("/proc/self/maps"));
        std::string answers;answers.reserve(364549ULL*8);
        uint64_t operations[7]={};
        for(size_t at=0;at<raw.size();at+=32) {
            const auto op=read_word(raw,at),a=read_word(raw,at+8),b=read_word(raw,at+16),c=read_word(raw,at+24);
            if(op>6||(op==0&&at!=0)||(at==0&&op!=0))throw std::runtime_error("complete operation ordering");
            ++operations[op];
            const auto result=observe(op,a,b,c);
            if(result.size()!=(op>=5?6:1))throw std::runtime_error("complete response framing");
            for(const auto value:result)append_word(answers,value);
        }
        if(answers.size()!=364549ULL*8||inner_exceptions!=9216||outer_exceptions!=9216)
            throw std::runtime_error("complete observed population");
        fresh(output/"answers.bin",answers);
        fresh(output/"maps-after.txt",whole("/proc/self/maps"));
        if(whole(requested)!=raw)throw std::runtime_error("input changed");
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
        fresh(output/"report.json",report.str());
        std::cout<<report.str();
        return 0;
    } catch(const std::exception& error) {
        std::cerr<<error.what()<<'\n';return 1;
    }
}
