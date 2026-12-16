// Actual official C10 layout and memory-format values; no HIA model or results.
#include <c10/core/Layout.h>
#include <c10/core/MemoryFormat.h>
#include <c10/util/Exception.h>
#include <torch/version.h>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <iterator>
#include <sstream>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <typeinfo>
#include <vector>
#include <unistd.h>

namespace fs = std::filesystem;
static_assert(TORCH_VERSION_MAJOR == 2 && TORCH_VERSION_MINOR == 15 && TORCH_VERSION_PATCH == 0);
#ifndef NDEBUG
#error "layout-memory-format reference requires the actual official release profile"
#endif

static std::string hex(const std::string& value) {
    static constexpr char digits[] = "0123456789abcdef";
    std::string result;
    result.reserve(value.size() * 2);
    for (const unsigned char byte : value) {
        result.push_back(digits[byte >> 4]);
        result.push_back(digits[byte & 15]);
    }
    return result;
}

static std::string whole_file(const fs::path& path) {
    std::ifstream stream(path, std::ios::binary);
    if (!stream) throw std::runtime_error("cannot open complete reference input");
    std::string value((std::istreambuf_iterator<char>(stream)),
                      std::istreambuf_iterator<char>());
    if (stream.bad()) throw std::runtime_error("incomplete reference input");
    return value;
}

static void write_new(const fs::path& path, const std::string& value) {
    if (fs::exists(path)) throw std::runtime_error("reference output already exists");
    std::ofstream stream(path, std::ios::binary);
    if (!stream) throw std::runtime_error("cannot create complete reference output");
    stream.write(value.data(), static_cast<std::streamsize>(value.size()));
    stream.flush();
    if (!stream) throw std::runtime_error("incomplete reference output");
}

static void c10_exception(std::ostream& output, const c10::Error& error) {
    output << "{\"kind\":\"raised\",\"exception\":{\"class\":\"c10::Error\","
           << "\"dynamic_type_hex\":\"" << hex(typeid(error).name()) << "\","
           << "\"message_hex\":\"" << hex(error.msg()) << "\","
           << "\"what_hex\":\"" << hex(error.what()) << "\","
           << "\"what_without_backtrace_hex\":\""
           << hex(error.what_without_backtrace()) << "\",\"context_hex\":[";
    bool first = true;
    for (const auto& context : error.context()) {
        if (!first) output << ',';
        first = false;
        output << '"' << hex(context) << '"';
    }
    output << "]}}";
}

static std::string json_string(const std::string& value) {
    std::string output = "\"";
    static constexpr char digits[] = "0123456789abcdef";
    for (const unsigned char byte : value) {
        if (byte == '"' || byte == '\\') {
            output.push_back('\\');
            output.push_back(static_cast<char>(byte));
        } else if (byte < 32) {
            output += "\\u00";
            output.push_back(digits[byte >> 4]);
            output.push_back(digits[byte & 15]);
        } else {
            output.push_back(static_cast<char>(byte));
        }
    }
    output.push_back('"');
    return output;
}

template <class E>
static void observe(std::ostream& output, size_t index, const char* request,
                    E value, bool count_only, const std::vector<std::string>& requests,
                    size_t& returned, size_t& raised, size_t& unexpected,
                    size_t& stream_calls, size_t& hash_calls) {
    if (index >= requests.size() || requests[index] != request)
        throw std::runtime_error("whole compiled request differs from frozen result-free input");
    output << "{\"index\":" << index << ",\"request\":" << request << ",\"outcome\":";
    try {
        using U = std::underlying_type_t<E>;
        const auto enum_value = static_cast<int64_t>(static_cast<U>(value));
        std::string stream_value;
        size_t hash_value = 0;
        if (!count_only) {
            std::ostringstream stream;
            ++stream_calls;
            stream << value;
            if (!stream) throw std::runtime_error("incomplete actual enum stream");
            stream_value = stream.str();
            ++hash_calls;
            hash_value = std::hash<E>{}(value);
        }
        output << "{\"kind\":\"returned\",\"result\":{\"enum_value\":" << enum_value
               << ",\"underlying_bytes\":" << sizeof(U)
               << ",\"underlying_signed\":" << (std::is_signed_v<U> ? "true" : "false")
               << ",\"enum_hash_decimal\":";
        if (count_only) output << "null"; else output << '"' << hash_value << '"';
        output << ",\"stream\":";
        if (count_only) output << "null"; else output << json_string(stream_value);
        output << ",\"stream_utf8_hex\":";
        if (count_only) output << "null"; else output << '"' << hex(stream_value) << '"';
        output << "}}";
        ++returned;
    } catch (const c10::Error& error) {
        c10_exception(output, error);
        ++raised;
    } catch (const std::exception& error) {
        output << "{\"kind\":\"raised\",\"exception\":{\"class\":\"std::exception\","
               << "\"dynamic_type_hex\":\"" << hex(typeid(error).name())
               << "\",\"what_hex\":\"" << hex(error.what()) << "\"}}";
        ++raised;
        ++unexpected;
    } catch (...) {
        output << "{\"kind\":\"raised\",\"exception\":{"
               << "\"class\":\"unclassified-nonstandard-exception\"}}";
        ++raised;
        ++unexpected;
    }
    output << "}\n";
    output.flush();
    if (!output) throw std::runtime_error("incomplete actual enum observation row");
}

int main(int argc, char** argv) {
    try {
        if (argc != 5 || std::string(argv[1]) != "--output" || std::string(argv[3]) != "--requests")
            throw std::runtime_error("exact layout-memory-format output and request arguments required");
        const fs::path output = fs::canonical(argv[2]);
        const fs::path requested = fs::canonical(argv[4]);
        if (!fs::is_directory(output) || !fs::is_empty(output))
            throw std::runtime_error("fresh empty layout-memory-format observation directory required");
        const auto source = whole_file(requested);
        if (source.empty() || source.back() != '\n')
            throw std::runtime_error("all newline-framed result-free requests are required");
        std::istringstream input(source);
        std::vector<std::string> requests;
        std::string line;
        while (std::getline(input, line)) requests.push_back(line);
        if (input.bad() || requests.size() != 24)
            throw std::runtime_error("complete actual 24-request population required");
        write_new(output / "maps-before.txt", whole_file("/proc/self/maps"));
        std::ofstream rows(output / "layout-memory-format-cpp-rows.jsonl", std::ios::binary);
        if (!rows) throw std::runtime_error("cannot create complete enum records");
        size_t returned = 0, raised = 0, unexpected = 0, stream_calls = 0, hash_calls = 0;
        observe(rows, 0, R"lmf({"enumerator":"Strided","family":"layout","index":0,"kind":"enum"})lmf", c10::Layout::Strided, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 1, R"lmf({"enumerator":"Sparse","family":"layout","index":1,"kind":"enum"})lmf", c10::Layout::Sparse, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 2, R"lmf({"enumerator":"SparseCsr","family":"layout","index":2,"kind":"enum"})lmf", c10::Layout::SparseCsr, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 3, R"lmf({"enumerator":"Mkldnn","family":"layout","index":3,"kind":"enum"})lmf", c10::Layout::Mkldnn, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 4, R"lmf({"enumerator":"SparseCsc","family":"layout","index":4,"kind":"enum"})lmf", c10::Layout::SparseCsc, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 5, R"lmf({"enumerator":"SparseBsr","family":"layout","index":5,"kind":"enum"})lmf", c10::Layout::SparseBsr, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 6, R"lmf({"enumerator":"SparseBsc","family":"layout","index":6,"kind":"enum"})lmf", c10::Layout::SparseBsc, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 7, R"lmf({"enumerator":"Jagged","family":"layout","index":7,"kind":"enum"})lmf", c10::Layout::Jagged, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 8, R"lmf({"enumerator":"Contiguous","family":"memory_format","index":8,"kind":"enum"})lmf", c10::MemoryFormat::Contiguous, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 9, R"lmf({"enumerator":"Preserve","family":"memory_format","index":9,"kind":"enum"})lmf", c10::MemoryFormat::Preserve, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 10, R"lmf({"enumerator":"ChannelsLast","family":"memory_format","index":10,"kind":"enum"})lmf", c10::MemoryFormat::ChannelsLast, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 11, R"lmf({"enumerator":"ChannelsLast3d","family":"memory_format","index":11,"kind":"enum"})lmf", c10::MemoryFormat::ChannelsLast3d, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 12, R"lmf({"expression":"c10::kStrided","family":"layout","index":12,"kind":"alias"})lmf", c10::kStrided, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 13, R"lmf({"expression":"c10::kSparse","family":"layout","index":13,"kind":"alias"})lmf", c10::kSparse, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 14, R"lmf({"expression":"c10::kSparseCsr","family":"layout","index":14,"kind":"alias"})lmf", c10::kSparseCsr, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 15, R"lmf({"expression":"c10::kMkldnn","family":"layout","index":15,"kind":"alias"})lmf", c10::kMkldnn, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 16, R"lmf({"expression":"c10::kSparseCsc","family":"layout","index":16,"kind":"alias"})lmf", c10::kSparseCsc, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 17, R"lmf({"expression":"c10::kSparseBsr","family":"layout","index":17,"kind":"alias"})lmf", c10::kSparseBsr, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 18, R"lmf({"expression":"c10::kSparseBsc","family":"layout","index":18,"kind":"alias"})lmf", c10::kSparseBsc, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 19, R"lmf({"expression":"c10::kJagged","family":"layout","index":19,"kind":"alias"})lmf", c10::kJagged, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 20, R"lmf({"expression":"c10::get_contiguous_memory_format()","family":"memory_format","index":20,"kind":"alias"})lmf", c10::get_contiguous_memory_format(), false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 21, R"lmf({"expression":"LEGACY_CONTIGUOUS_MEMORY_FORMAT","family":"memory_format","index":21,"kind":"alias"})lmf", LEGACY_CONTIGUOUS_MEMORY_FORMAT, false, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 22, R"lmf({"enumerator":"NumOptions","family":"layout","index":22,"kind":"count"})lmf", c10::Layout::NumOptions, true, requests, returned, raised, unexpected, stream_calls, hash_calls);
        observe(rows, 23, R"lmf({"enumerator":"NumOptions","family":"memory_format","index":23,"kind":"count"})lmf", c10::MemoryFormat::NumOptions, true, requests, returned, raised, unexpected, stream_calls, hash_calls);
        rows.close();
        if (!rows || returned + raised != requests.size())
            throw std::runtime_error("incomplete actual enum population");
        write_new(output / "maps-after.txt", whole_file("/proc/self/maps"));
        std::ostringstream report;
        report << "{\"schema\":\"heptatorch.layout-memory-format.actual-cpp-reference.v1\","
               << "\"status\":\"OBSERVED_COMPLETE_LAYOUT_MEMORY_FORMAT_CPP_VALUES\","
               << "\"pid\":" << getpid() << ",\"ppid\":" << getppid()
               << ",\"requests\":" << requests.size()
               << ",\"returned\":" << returned << ",\"raised\":" << raised
               << ",\"stream_calls\":" << stream_calls << ",\"hash_calls\":" << hash_calls
               << ",\"unexpected_exceptions\":" << unexpected
               << ",\"release_NDEBUG\":true"
               << ",\"compiler_version_hex\":\"" << hex(__VERSION__) << '"'
               << ",\"torch_version_macro_hex\":\"" << hex(TORCH_VERSION) << '"';
#ifdef _GLIBCXX_USE_CXX11_ABI
        report << ",\"glibcxx_cxx11_abi\":" << _GLIBCXX_USE_CXX11_ABI;
#else
        report << ",\"glibcxx_cxx11_abi\":null";
#endif
        report << ",\"actual_Torch_native_executed\":true,\"HIA_executed\":false,"
               << "\"Python_Torch_imported\":false,\"candidate_values_read\":false,"
               << "\"native_schema_qualified\":false}\n";
        write_new(output / "layout-memory-format-cpp-report.json", report.str());
        std::cout << "{\"actual_enum_requests\":" << requests.size()
                  << ",\"returned\":" << returned << ",\"raised\":" << raised
                  << ",\"stream_calls\":" << stream_calls << ",\"hash_calls\":" << hash_calls
                  << ",\"unexpected_exceptions\":" << unexpected << "}\n";
        return unexpected == 0 ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << "complete layout-memory-format reference failed: " << error.what() << '\n';
        return 1;
    }
}
