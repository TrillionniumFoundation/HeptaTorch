// Independent official ATen reference: no HIA library or candidate values.
#include <ATen/ops/can_cast.h>
#include <ATen/ops/promote_types.h>
#include <c10/core/ScalarType.h>
#include <c10/util/Exception.h>
#include <torch/version.h>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <sstream>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <typeinfo>
#include <unistd.h>

namespace fs = std::filesystem;
static_assert(TORCH_VERSION_MAJOR == 2 && TORCH_VERSION_MINOR == 15 && TORCH_VERSION_PATCH == 0);
static_assert(static_cast<int>(c10::ScalarType::Undefined) == 47);
static_assert(static_cast<int>(c10::ScalarType::NumOptions) == 48);
static_assert(std::is_same_v<
    decltype(at::can_cast(c10::ScalarType::Byte, c10::ScalarType::Byte)), bool>);
static_assert(std::is_same_v<
    decltype(at::promote_types(c10::ScalarType::Byte, c10::ScalarType::Byte)),
    c10::ScalarType>);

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

int main(int argc, char** argv) {
    try {
        if (argc != 3 || std::string(argv[1]) != "--output")
            throw std::runtime_error("usage: reference --output fresh-existing-directory");
        const fs::path output = fs::canonical(argv[2]);
        if (!fs::is_directory(output) || !fs::is_empty(output))
            throw std::runtime_error("reference requires an empty output directory");
        write_new(output / "maps-before.txt", whole_file("/proc/self/maps"));
        const fs::path rows_path = output / "rows.jsonl";
        if (fs::exists(rows_path)) throw std::runtime_error("reference rows already exist");
        std::ofstream rows(rows_path, std::ios::binary);
        if (!rows) throw std::runtime_error("cannot create complete reference rows");
        std::array<std::uint64_t, 2> returned{0, 0}, raised{0, 0};
        std::uint64_t index = 0, unexpected = 0;
        constexpr int count = static_cast<int>(c10::ScalarType::NumOptions);
        for (int api = 0; api != 2; ++api) {
            for (int left = 0; left != count; ++left) {
                for (int right = 0; right != count; ++right) {
                    const auto a = static_cast<c10::ScalarType>(left);
                    const auto b = static_cast<c10::ScalarType>(right);
                    rows << "{\"index\":" << index
                         << ",\"request\":[" << api << ',' << left << ',' << right
                         << "],\"left_name_hex\":\"" << hex(c10::toString(a))
                         << "\",\"right_name_hex\":\"" << hex(c10::toString(b))
                         << "\",\"outcome\":";
                    try {
                        if (api == 0) {
                            const bool value = at::can_cast(a, b);
                            rows << "{\"kind\":\"returned\",\"type\":\"bool\",\"value\":"
                                 << (value ? "true" : "false") << '}';
                        } else {
                            const c10::ScalarType value = at::promote_types(a, b);
                            rows << "{\"kind\":\"returned\",\"type\":\"ScalarType\",\"value\":"
                                 << static_cast<int>(value) << '}';
                        }
                        ++returned[api];
                    } catch (const c10::Error& error) {
                        c10_exception(rows, error);
                        ++raised[api];
                    } catch (const std::exception& error) {
                        rows << "{\"kind\":\"raised\",\"exception\":{"
                             << "\"class\":\"std::exception\","
                             << "\"dynamic_type_hex\":\"" << hex(typeid(error).name())
                             << "\",\"what_hex\":\"" << hex(error.what()) << "\"}}";
                        ++raised[api];
                        ++unexpected;
                    } catch (...) {
                        rows << "{\"kind\":\"raised\",\"exception\":{"
                             << "\"class\":\"unclassified-nonstandard-exception\"}}";
                        ++raised[api];
                        ++unexpected;
                    }
                    rows << "}\n";
                    rows.flush();
                    if (!rows) throw std::runtime_error("incomplete actual reference row");
                    ++index;
                }
            }
        }
        rows.close();
        if (!rows || index != 4608)
            throw std::runtime_error("incomplete 48-by-48-by-2 actual reference population");
        write_new(output / "maps-after.txt", whole_file("/proc/self/maps"));
        std::ostringstream report;
        report << "{\"schema\":\"heptatorch.dtype-native-domain.actual-cpp-reference.v1\","
               << "\"status\":\"OBSERVED_COMPLETE4608_ATEN_NATIVE_CALLS\","
               << "\"pid\":" << getpid() << ",\"ppid\":" << getppid()
               << ",\"calls\":" << index
               << ",\"dtype_count\":48,\"undefined\":47,\"num_options\":48,"
               << "\"returned\":[" << returned[0] << ',' << returned[1]
               << "],\"raised\":[" << raised[0] << ',' << raised[1]
               << "],\"unexpected_exceptions\":" << unexpected
               << ",\"compiler_version_hex\":\"" << hex(__VERSION__) << '"'
               << ",\"torch_version_macro_hex\":\"" << hex(TORCH_VERSION) << '"';
#ifdef _GLIBCXX_USE_CXX11_ABI
        report << ",\"glibcxx_cxx11_abi\":" << _GLIBCXX_USE_CXX11_ABI;
#else
        report << ",\"glibcxx_cxx11_abi\":null";
#endif
        report << ",\"actual_Torch_native_executed\":true,"
               << "\"HIA_executed\":false,\"Python_Torch_imported\":false,"
               << "\"candidate_values_read\":false,\"native_schema_qualified\":false}\n";
        write_new(output / "report.json", report.str());
        std::cout << "{\"actual_ATen_calls\":" << index
                  << ",\"unexpected_exceptions\":" << unexpected << "}\n";
        return unexpected == 0 ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << "complete ATen reference failed: " << error.what() << '\n';
        return 1;
    }
}
