"""3 documented test cases (normal, invalid, edge) - run: python test_cases.py"""
from sahulat_tools import parse_amount, clean_area, clean_method, late_cancellation_fee

tests = []
# Test 1 - NORMAL: text amount and messy area/method are cleaned correctly
got = (parse_amount("1,500 PKR"), clean_area("  pechs "), clean_method("jazz cash"))
tests.append(("1. Normal", "parse_amount('1,500 PKR'), clean_area('  pechs '), clean_method('jazz cash')",
              "(1500.0, 'PECHS', 'JazzCash')", str(got), "PASS" if got == (1500.0, "PECHS", "JazzCash") else "FAIL"))
# Test 2 - INVALID: negative hours must give a clear error, not a crash or a wrong fee
try:
    late_cancellation_fee("Home Services", -1); actual2 = "no error (wrong)"
except ValueError as e:
    actual2 = f"ValueError: {e}"
tests.append(("2. Invalid", "late_cancellation_fee('Home Services', -1)", "ValueError: Hours cannot be negative", actual2,
              "PASS" if actual2 == "ValueError: Hours cannot be negative" else "FAIL"))
# Test 3 - EDGE: exactly 2 hours before slot = free cancellation boundary; 1.9h = PKR 200 for Home Services, 0 for Health
got3 = (late_cancellation_fee("Home Services", 2), late_cancellation_fee("Home Services", 1.9), late_cancellation_fee("Health", 1))
tests.append(("3. Edge", "fee at exactly 2h, at 1.9h (Home), at 1h (Health)", "(0, 200, 0)", str(got3),
              "PASS" if got3 == (0, 200, 0) else "FAIL"))

print(f"{'Case':12} {'Input':55} {'Expected':38} {'Actual':38} Result")
for t in tests: print(f"{t[0]:12} {t[1]:55} {t[2]:38} {t[3]:38} {t[4]}")
with open("TEST_CASES.md", "w") as f:
    f.write("# Test Cases\n\n| Case | Input | Expected | Actual | Result |\n|---|---|---|---|---|\n")
    for t in tests: f.write(f"| {t[0]} | {t[1]} | {t[2]} | {t[3]} | {t[4]} |\n")
print("\nAll PASS" if all(t[4]=="PASS" for t in tests) else "\nSOME FAILED")
