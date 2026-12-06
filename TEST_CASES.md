# Test Cases

| Case | Input | Expected | Actual | Result |
|---|---|---|---|---|
| 1. Normal | parse_amount('1,500 PKR'), clean_area('  pechs '), clean_method('jazz cash') | (1500.0, 'PECHS', 'JazzCash') | (1500.0, 'PECHS', 'JazzCash') | PASS |
| 2. Invalid | late_cancellation_fee('Home Services', -1) | ValueError: Hours cannot be negative | ValueError: Hours cannot be negative | PASS |
| 3. Edge | fee at exactly 2h, at 1.9h (Home), at 1h (Health) | (0, 200, 0) | (0, 200, 0) | PASS |
