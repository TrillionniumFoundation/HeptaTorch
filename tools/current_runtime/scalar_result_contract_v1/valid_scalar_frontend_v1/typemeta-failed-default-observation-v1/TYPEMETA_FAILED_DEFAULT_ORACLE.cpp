#if defined(TORCH_STABLE_ONLY) || defined(TORCH_TARGET_VERSION)
#error "Observer requires the exact complete upstream header bodies"
#endif
// Exact C10/ATen Scalar_Scalar observation against the fixed original wheel.
// No tensor values or model output stand in for the scalar contract.
#include <ATen/ops/result_type_native.h>
#include <c10/core/DefaultDtype.h>
#include <c10/core/Scalar.h>
#include <c10/core/ScalarTypeToTypeMeta.h>
#include <c10/core/SymNodeImpl.h>
#include <c10/util/Exception.h>
#include <c10/util/complex.h>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

static std::uint64_t guarded_values = 0;
class TypeOnlyNode final : public c10::SymNodeImpl {
 public:
  explicit TypeOnlyNode(int tag) : tag_(tag) {}
  bool is_int() override { return tag_ == 6; }
  bool is_float() override { return tag_ == 5; }
  bool is_bool() override { return tag_ == 7; }
  bool has_hint() override { return false; }
  std::string str() override { return "scalar_result_type_only_symbol"; }
  std::int64_t guard_int(const char*, std::int64_t) override {
    ++guarded_values; throw std::runtime_error("unexpected symbolic int value evaluation");
  }
  double guard_float(const char*, std::int64_t) override {
    ++guarded_values; throw std::runtime_error("unexpected symbolic float value evaluation");
  }
  bool guard_bool(const char*, std::int64_t) override {
    ++guarded_values; throw std::runtime_error("unexpected symbolic bool value evaluation");
  }
  std::int64_t int_() override {
    ++guarded_values; throw std::runtime_error("unexpected symbolic int conversion");
  }
  bool bool_() override {
    ++guarded_values; throw std::runtime_error("unexpected symbolic bool conversion");
  }
 private:
  int tag_;
};

static double double_bits(std::uint64_t bits) {
  double value; static_assert(sizeof(value) == sizeof(bits));
  std::memcpy(&value, &bits, sizeof(value)); return value;
}
static std::int64_t int_bits(std::uint64_t bits) {
  std::int64_t value; static_assert(sizeof(value) == sizeof(bits));
  std::memcpy(&value, &bits, sizeof(value)); return value;
}
static c10::Scalar scalar(int tag, std::uint64_t low, std::uint64_t high) {
  switch (tag) {
    case 0: return c10::Scalar(double_bits(low));
    case 1: return c10::Scalar(int_bits(low));
    case 2: return c10::Scalar(low);
    case 3: return c10::Scalar(c10::complex<double>(double_bits(low), double_bits(high)));
    case 4: return c10::Scalar(low != 0);
    case 5: return c10::Scalar(c10::SymFloat(c10::SymNode(c10::make_intrusive<TypeOnlyNode>(5))));
    case 6: return c10::Scalar(c10::SymInt(c10::SymNode(c10::make_intrusive<TypeOnlyNode>(6))));
    case 7: return c10::Scalar(c10::SymBool(c10::SymNode(c10::make_intrusive<TypeOnlyNode>(7))));
    default: throw std::invalid_argument("observer only constructs the eight valid Scalar kinds");
  }
}
static std::string hex(const std::string& value) {
  constexpr char alphabet[] = "0123456789abcdef";
  std::string result; result.reserve(value.size() * 2);
  for (unsigned char byte : value) { result.push_back(alphabet[byte >> 4]); result.push_back(alphabet[byte & 15]); }
  return result;
}
static int current_default() {
  return static_cast<int>(c10::typeMetaToScalarType(c10::get_default_dtype()));
}
static int current_complex() {
  return static_cast<int>(c10::typeMetaToScalarType(c10::get_default_complex_dtype()));
}

// New observation population: valid registered non-scalar TypeMeta assignment.
// It preserves the original Scalar constructors and symbol-value tripwires.
#include <type_traits>
static std::uint16_t meta_index(caffe2::TypeMeta value) {
  static_assert(sizeof(value) == sizeof(std::uint16_t));
  static_assert(std::is_trivially_copyable_v<caffe2::TypeMeta>);
  std::uint16_t index;
  std::memcpy(&index, &value, sizeof(index));
  return index;
}
static void snapshot() {
  std::cout << meta_index(c10::get_default_dtype()) << '\t'
            << static_cast<int>(c10::get_default_dtype_as_scalartype()) << '\t'
            << meta_index(c10::get_default_complex_dtype());
}
struct InputClass { int tag; std::uint64_t low; std::uint64_t high; };
int main(int argc, char** argv) {
  if (argc != 2) return 7;
  static_assert(static_cast<int>(c10::ScalarType::NumOptions) == 48);
  const auto bad = caffe2::TypeMeta::Make<std::string>();
  const auto bad_index = meta_index(bad);
  std::cout << "HEADER\tTYPEMETA_DEFAULT_FAILURE_V1\t48\t" << sizeof(caffe2::TypeMeta)
            << '\t' << bad_index << '\t' << bad.isScalarType() << '\t';
  snapshot(); std::cout << '\n';
  const InputClass inputs[] = {
    {0,0x3ff4000000000000ULL,0}, {1,18446744073709551612ULL,0},
    {2,9223372036854775807ULL,0}, {2,9223372036854775808ULL,0},
    {3,0x3ff8000000000000ULL,0xc004000000000000ULL}, {4,1,0},
    {5,17,0}, {6,23,0}, {7,41,0}
  };
  std::uint64_t count = 0, setters = 0;
  for (int old_dtype = 0; old_dtype < 48; ++old_dtype) {
    c10::set_default_dtype(c10::scalarTypeToTypeMeta(static_cast<c10::ScalarType>(old_dtype)));
    std::cout << "BEFORE\t" << old_dtype << '\t'; snapshot(); std::cout << '\n';
    std::string error, error_type;
    try { c10::set_default_dtype(bad); }
    catch (const c10::Error& e) { error_type="c10::Error"; error=e.what_without_backtrace(); }
    catch (const std::exception& e) { error_type="std::exception"; error=e.what(); }
    std::cout << "SET\t" << old_dtype << '\t' << bad_index << '\t'; snapshot();
    std::cout << '\t' << (c10::get_default_dtype() == bad) << '\t'
              << error_type << '\t' << hex(error) << '\n';
    ++setters;
    for (int ai = 0; ai < 9; ++ai) for (int bi = 0; bi < 9; ++bi) {
      const auto old_guards=guarded_values;
      auto a=scalar(inputs[ai].tag,inputs[ai].low,inputs[ai].high);
      auto b=scalar(inputs[bi].tag,inputs[bi].low,inputs[bi].high);
      const int at=static_cast<int>(a.type()),bt=static_cast<int>(b.type());
      std::cout << "Q\t" << count << '\t' << old_dtype << '\t' << ai << '\t' << bi
                << '\t' << at << '\t' << bt << '\t'; snapshot(); std::cout << '\t';
      int result=-1;error.clear();error_type.clear();
      try { result=static_cast<int>(at::native::result_type(a,b)); }
      catch (const c10::Error& e) { error_type="c10::Error"; error=e.what_without_backtrace(); }
      catch (const std::exception& e) { error_type="std::exception"; error=e.what(); }
      std::cout << result << '\t'; snapshot();
      std::cout << '\t' << guarded_values << '\t' << error_type << '\t' << hex(error) << '\n';
      if (guarded_values != old_guards) return 4;
      ++count;
    }
  }
  c10::set_default_dtype(c10::scalarTypeToTypeMeta(c10::ScalarType::Float));
  std::cout << "EOF\t" << setters << '\t' << count << '\t' << guarded_values << '\t';
  snapshot(); std::cout << '\n';
  std::ifstream maps("/proc/self/maps", std::ios::binary);
  std::ofstream saved_maps(argv[1],std::ios::binary|std::ios::trunc);
  saved_maps << maps.rdbuf();
  if (!maps.good() || !saved_maps.good()) return 8;
  return std::cout.good() ? 0 : 6;
}
