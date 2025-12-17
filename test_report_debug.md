# Test Smell Detection Report

**Generated:** 2025-12-17 10:48:34

## 📊 Summary
- **Project Path:** `./examples/python-project`
- **Language:** PYTHON
- **Total Test Files:** 2
- **Total Test Smells Found:** 7

## 📈 Test Smells by Type

| Test Smell | Count |
|------------|-------|
| Assertion Roulette | 4 |
| Ignored Test | 2 |
| Long Test | 1 |

## 🚨 Test Smells by Severity

| Severity | Count |
|----------|-------|
| 🟠 HIGH | 2 |
| 🟡 MEDIUM | 4 |
| 🟢 LOW | 1 |

## 📁 Files with Most Test Smells

| File | Count |
|------|-------|
| `test_calculator.py` | 6 |
| `test_user_service.py` | 1 |

## 🔍 Detailed Findings

### Assertion Roulette (4 occurrences)

#### test_calculator.py:147
- **Method:** `test_multiple_assertions_no_messages`
- **Severity:** 🟡 MEDIUM
- **Description:** Método de teste 'test_multiple_assertions_no_messages' tem 5 asserções sem mensagens descritivas.
- **Suggestion:** Adicione mensagens descritivas às asserções para facilitar a identificação de falhas. Exemplo: assert x == y, 'X deveria ser igual a Y'
- **Details:** assertion_count: 5

#### test_calculator.py:38
- **Method:** `test_addition_with_assertion_roulette`
- **Severity:** 🟡 MEDIUM
- **Description:** Método de teste 'test_addition_with_assertion_roulette' tem 5 asserções sem mensagens descritivas.
- **Suggestion:** Adicione mensagens descritivas às asserções para facilitar a identificação de falhas. Exemplo: assert x == y, 'X deveria ser igual a Y'
- **Details:** assertion_count: 5

#### test_calculator.py:66
- **Method:** `test_division_very_long_test`
- **Severity:** 🟡 MEDIUM
- **Description:** Método de teste 'test_division_very_long_test' tem 13 asserções sem mensagens descritivas.
- **Suggestion:** Adicione mensagens descritivas às asserções para facilitar a identificação de falhas. Exemplo: assert x == y, 'X deveria ser igual a Y'
- **Details:** assertion_count: 13

#### test_user_service.py:50
- **Method:** `test_user_operations_with_many_assertions`
- **Severity:** 🟡 MEDIUM
- **Description:** Método de teste 'test_user_operations_with_many_assertions' tem 6 asserções sem mensagens descritivas.
- **Suggestion:** Adicione mensagens descritivas às asserções para facilitar a identificação de falhas. Exemplo: assert x == y, 'X deveria ser igual a Y'
- **Details:** assertion_count: 6

### Ignored Test (2 occurrences)

#### test_calculator.py:140
- **Method:** `test_advanced_operations`
- **Severity:** 🟠 HIGH
- **Description:** Método de teste 'test_advanced_operations' está marcado para ser ignorado/pulado. Razão: Não implementado ainda
- **Suggestion:** Investigue por que este teste está sendo ignorado. Corrija o teste ou remova-o se não for mais necessário.
- **Details:** skip_reason: Não implementado ainda

#### test_calculator.py:61
- **Method:** `test_multiplication_ignored`
- **Severity:** 🟠 HIGH
- **Description:** Método de teste 'test_multiplication_ignored' está marcado para ser ignorado/pulado. Razão: Teste ignorado temporariamente
- **Suggestion:** Investigue por que este teste está sendo ignorado. Corrija o teste ou remova-o se não for mais necessário.
- **Details:** skip_reason: Teste ignorado temporariamente

### Long Test (1 occurrences)

#### test_calculator.py:66
- **Method:** `test_division_very_long_test`
- **Severity:** 🟢 LOW
- **Description:** Método de teste 'test_division_very_long_test' é muito longo com 63 linhas.
- **Suggestion:** Considere dividir este teste em múltiplos testes menores, cada um focando em um aspecto específico. Extraia setup comum para métodos fixtures.
- **Details:** line_count: 63, threshold: 50

## 💡 Recommendations

- **Priority:** Fix 4 Assertion Roulette issues by adding descriptive messages to assertions. This will make debugging easier when tests fail.
- Review 2 high-severity issues soon to prevent test suite degradation.

**General Best Practices:**
- Keep tests small, focused, and readable
- Use descriptive test names and assertion messages
- Extract common setup/teardown logic into fixtures
- Regularly review and maintain your test suite
- Use static analysis tools (like this one!) in your CI/CD pipeline