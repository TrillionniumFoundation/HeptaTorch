// Actual release C10 device values: no HIA library or expected model.
#include <c10/core/Device.h>
#include <c10/core/DeviceType.h>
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
static_assert(c10::COMPILE_TIME_MAX_DEVICE_TYPES == 21);
static_assert(sizeof(c10::DeviceIndex) == 1 && std::is_signed_v<c10::DeviceIndex>);
static_assert(sizeof(c10::DeviceType) == 1);
#ifndef NDEBUG
#error "device-value reference must match the official release NDEBUG domain"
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

static std::string unhex(const std::string& value) {
    if (value.size() % 2) throw std::runtime_error("odd complete parser input");
    std::string result;
    for (size_t offset = 0; offset < value.size(); offset += 2) {
        unsigned byte = 0;
        for (unsigned part = 0; part != 2; ++part) {
            const char c = value[offset + part];
            if (c >= '0' && c <= '9') byte = byte * 16 + unsigned(c - '0');
            else if (c >= 'a' && c <= 'f') byte = byte * 16 + unsigned(c - 'a' + 10);
            else throw std::runtime_error("noncanonical complete parser input");
        }
        result.push_back(static_cast<char>(byte));
    }
    return result;
}

static void snapshot(std::ostream& output, const c10::Device& device) {
    const auto type = device.type();
    const int index = device.index();
    const bool has_index = device.has_index();
    const auto hash_value = std::hash<c10::Device>{}(device);
    const std::string str_value = device.str();
    const std::string lower = c10::DeviceTypeName(type, true);
    const std::string upper = c10::DeviceTypeName(type, false);
    const bool supports = device.supports_as_strided();
    output << "{\"type\":" << static_cast<int>(type) << ",\"index\":" << index
           << ",\"has_index\":" << (has_index ? "true" : "false")
           << ",\"hash_decimal\":\"" << hash_value
           << "\",\"str_hex\":\"" << hex(str_value)
           << "\",\"lower_hex\":\"" << hex(lower) << "\",\"upper_hex\":\"" << hex(upper)
           << "\",\"supports_as_strided\":" << (supports ? "true" : "false") << '}';
}

int main(int argc, char** argv) {
    try {
        if (argc != 5 || std::string(argv[1]) != "--output"
            || std::string(argv[3]) != "--parser-inputs")
            throw std::runtime_error("exact device-value output and parser-input arguments required");
        const fs::path output = fs::canonical(argv[2]);
        const fs::path parser_input = fs::canonical(argv[4]);
        if (!fs::is_directory(output) || !fs::is_empty(output))
            throw std::runtime_error("fresh empty device-value observation directory required");
        const std::string private_before = c10::get_privateuse1_backend();
        const bool registered_before = c10::is_privateuse1_backend_registered();
        if (registered_before)
            throw std::runtime_error("device-value reference requires initial PrivateUse1 registry");
        write_new(output / "maps-before.txt", whole_file("/proc/self/maps"));
        std::ofstream descriptors(output / "device-value-cpp-descriptors.jsonl", std::ios::binary);
        if (!descriptors) throw std::runtime_error("cannot create complete device descriptor records");
        size_t count = 0;
        for (int type = 0; type != c10::COMPILE_TIME_MAX_DEVICE_TYPES; ++type) {
            for (int byte = 0; byte != 256; ++byte) {
                const int signed_index = byte < 128 ? byte : byte - 256;
                const c10::Device device(static_cast<c10::DeviceType>(type),
                                         static_cast<c10::DeviceIndex>(signed_index));
                descriptors << "{\"index\":" << count << ",\"request\":[" << type << ',' << byte
                            << "],\"actual\":";
                snapshot(descriptors, device);
                descriptors << "}\n";
                ++count;
            }
        }
        descriptors.close();
        if (!descriptors || count != 5376)
            throw std::runtime_error("incomplete actual 21-by-256 descriptor population");

        const std::string parser_bytes = whole_file(parser_input);
        if (parser_bytes.empty() || parser_bytes.back() != '\n')
            throw std::runtime_error("entire newline-framed parser input is required");
        std::istringstream source(parser_bytes);
        std::ofstream parsers(output / "device-value-cpp-parser.jsonl", std::ios::binary);
        if (!parsers) throw std::runtime_error("cannot create complete device parser records");
        size_t parser_count = 0, returned = 0, raised = 0, unexpected = 0;
        std::string line;
        while (std::getline(source, line)) {
            const std::string raw = unhex(line);
            parsers << "{\"index\":" << parser_count << ",\"input_hex\":\"" << hex(raw)
                    << "\",\"outcome\":";
            try {
                const c10::Device device(raw);
                parsers << "{\"kind\":\"returned\",\"actual\":";
                snapshot(parsers, device);
                parsers << '}';
                ++returned;
            } catch (const c10::Error& error) {
                c10_exception(parsers, error);
                ++raised;
            } catch (const std::exception& error) {
                parsers << "{\"kind\":\"raised\",\"exception\":{\"class\":\"std::exception\","
                        << "\"dynamic_type_hex\":\"" << hex(typeid(error).name())
                        << "\",\"what_hex\":\"" << hex(error.what()) << "\"}}";
                ++raised;
                ++unexpected;
            } catch (...) {
                parsers << "{\"kind\":\"raised\",\"exception\":{"
                        << "\"class\":\"unclassified-nonstandard-exception\"}}";
                ++raised;
                ++unexpected;
            }
            parsers << "}\n";
            parsers.flush();
            if (!parsers) throw std::runtime_error("incomplete actual device parser record");
            ++parser_count;
        }
        parsers.close();
        if (!parsers || source.bad())
            throw std::runtime_error("incomplete actual device parser population");
        const std::string private_after = c10::get_privateuse1_backend();
        const bool registered_after = c10::is_privateuse1_backend_registered();
        write_new(output / "maps-after.txt", whole_file("/proc/self/maps"));
        std::ostringstream report;
        report << "{\"schema\":\"heptatorch.device-value.actual-cpp-reference.v1\","
               << "\"status\":\"OBSERVED_COMPLETE_DEVICE_CPP_VALUES\","
               << "\"pid\":" << getpid() << ",\"ppid\":" << getppid()
               << ",\"descriptor_constructions\":" << count
               << ",\"descriptor_property_calls\":" << count * 8
               << ",\"parser_calls\":" << parser_count << ",\"parser_returned\":" << returned
               << ",\"parser_raised\":" << raised << ",\"parser_property_calls\":" << returned * 8
               << ",\"unexpected_exceptions\":" << unexpected
               << ",\"device_types\":21,\"index_bytes\":256,\"release_NDEBUG\":true"
               << ",\"privateuse1_before_hex\":\"" << hex(private_before)
               << "\",\"privateuse1_after_hex\":\"" << hex(private_after)
               << "\",\"privateuse1_registered_before\":" << (registered_before ? "true" : "false")
               << ",\"privateuse1_registered_after\":" << (registered_after ? "true" : "false")
               << ",\"privateuse1_registry_reads\":4"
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
        write_new(output / "device-value-cpp-report.json", report.str());
        std::cout << "{\"actual_C10_descriptor_constructions\":" << count
                  << ",\"actual_C10_parser_calls\":" << parser_count
                  << ",\"unexpected_exceptions\":" << unexpected << "}\n";
        return unexpected == 0 && private_before == private_after && !registered_after ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << "complete device-value reference failed: " << error.what() << '\n';
        return 1;
    }
}
