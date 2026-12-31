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

// Input rows are explicit frozen requests, not generated expected results.
// Q id default tagA lowA highA tagB lowB highB
int main(int argc, char** argv) {
  if (argc != 2) return 7;
  static_assert(static_cast<int>(c10::ScalarType::NumOptions) == 48);
  std::cout << "HEADER\t48\t" << current_default() << '\t' << current_complex() << '\n';
  char operation; std::uint64_t id, a_low, a_high, b_low, b_high;
  int dtype, a_tag, b_tag; std::uint64_t count = 0;
  while (std::cin >> operation >> id >> dtype >> a_tag >> a_low >> a_high >> b_tag >> b_low >> b_high) {
    if (operation != 'Q' || dtype < 0 || dtype >= 48 || a_tag < 0 || a_tag >= 8 || b_tag < 0 || b_tag >= 8) return 2;
    if ((a_tag != 3 && a_high != 0) || (b_tag != 3 && b_high != 0)
        || (a_tag == 4 && a_low > 1) || (b_tag == 4 && b_low > 1)) return 3;
    const auto old_guards = guarded_values;
    c10::set_default_dtype(c10::scalarTypeToTypeMeta(static_cast<c10::ScalarType>(dtype)));
    auto a = scalar(a_tag, a_low, a_high); auto b = scalar(b_tag, b_low, b_high);
    const int a_type = static_cast<int>(a.type()), b_type = static_cast<int>(b.type());
    int result = -1; std::string error; std::string error_type;
    try { result = static_cast<int>(at::native::result_type(a, b)); }
    catch (const c10::Error& e) { error_type = "c10::Error"; error = e.what_without_backtrace(); }
    catch (const std::exception& e) { error_type = "std::exception"; error = e.what(); }
    if (guarded_values != old_guards) return 4;
    std::cout << "Q\t" << id << '\t' << dtype << '\t' << a_type << '\t' << b_type
              << '\t' << result << '\t' << current_default() << '\t' << current_complex()
              << '\t' << guarded_values << '\t' << error_type << '\t' << hex(error) << '\n';
    ++count;
  }
  if (!std::cin.eof()) return 5;
  c10::set_default_dtype(c10::scalarTypeToTypeMeta(c10::ScalarType::Float));
  std::cout << "EOF\t" << count << '\t' << guarded_values << '\t' << current_default() << '\n';
  std::ifstream maps("/proc/self/maps", std::ios::binary);
  std::ofstream saved_maps(argv[1], std::ios::binary | std::ios::trunc);
  saved_maps << maps.rdbuf();
  if (!maps.good() || !saved_maps.good()) return 8;
  return std::cout.good() ? 0 : 6;
}
