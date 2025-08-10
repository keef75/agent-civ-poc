# Property-Based Test Suite for add_fractions

This directory contains a comprehensive test suite for the `add_fractions` function, including:

## Test Types

### 1. Original Unit Tests (`test_add_fractions.py`)
- **Purpose**: Basic functionality and known edge cases
- **Coverage**: Simple cases, reduction, negatives, improper fractions
- **Tests**: 7 tests including 3 adversarial edge cases

### 2. Property-Based Tests (`test_add_fractions_property.py`)
- **Framework**: Hypothesis for automated test case generation
- **Coverage**: Mathematical properties (commutativity, associativity, identity)
- **Tests**: 12+ property-based test classes with hundreds of generated cases

### 3. SymPy Equivalence Tests (`test_add_fractions_property.py`)
- **Purpose**: Mathematical correctness verification against SymPy
- **Coverage**: Comprehensive test cases with known mathematical results
- **Tests**: Reference implementation comparison and precision validation

### 4. Integration Tests (`test_comprehensive.py`)
- **Purpose**: Cross-validation between different test approaches
- **Coverage**: Performance, memory, boundary values, equivalence classes
- **Tests**: Integration scenarios and regression detection

## Running Tests

### Quick Test Run
```bash
# Set Python path and run basic tests
PYTHONPATH=. python -m pytest tests/test_add_fractions.py -v

# Run with property tests (quick profile)
PYTHONPATH=. python -m pytest tests/test_add_fractions_property.py::TestAddFractionsProperties::test_commutativity --hyp-profile=quick -v
```

### Complete Test Suite
```bash
# Run all tests with comprehensive coverage
PYTHONPATH=. python -m pytest tests/ -v --hyp-profile=quick -m "not slow"

# Run with different Hypothesis profiles
PYTHONPATH=. python -m pytest tests/ --hyp-profile=thorough  # More examples
PYTHONPATH=. python -m pytest tests/ --hyp-profile=debug    # Verbose output
```

### Test Categories
```bash
# Original + adversarial tests only
PYTHONPATH=. python -m pytest tests/test_add_fractions.py -v

# Property-based tests only  
PYTHONPATH=. python -m pytest tests/test_add_fractions_property.py -v --hyp-profile=quick

# SymPy equivalence tests only
PYTHONPATH=. python -m pytest tests/test_add_fractions_property.py::TestSymPyEquivalenceSuite -v

# Integration tests only
PYTHONPATH=. python -m pytest tests/test_comprehensive.py -v

# Performance tests (marked as slow)
PYTHONPATH=. python -m pytest tests/ -v --run-slow
```

## Test Configuration

### Hypothesis Profiles
- **default**: 100 examples, 2s deadline (balanced)
- **quick**: 10 examples, 1s deadline (CI/fast feedback)
- **thorough**: 1000 examples, 10s deadline (comprehensive)
- **debug**: 10 examples, verbose output (debugging)

### Pytest Configuration
- **Configuration File**: `pytest.ini`
- **Test Discovery**: Automatic discovery of `test_*.py` files
- **Markers**: `@pytest.mark.slow` for performance tests
- **Python Path**: Configured to find `solution.py`

## Test Coverage Analysis

### Mathematical Properties Tested
1. **Commutativity**: `a + b = b + a`
2. **Associativity**: `(a + b) + c = a + (b + c)`
3. **Identity**: `a + 0 = a`
4. **Inverse**: `a + (-a) = 0`
5. **Canonical Form**: Result always has positive denominator and is reduced

### Edge Cases Covered
1. **Zero handling**: Various zero numerator scenarios
2. **Negative denominators**: Canonical form normalization
3. **Large numbers**: Performance and precision limits
4. **Reduction**: GCD calculation correctness
5. **Boundary values**: Min/max integer scenarios

### Equivalence Validation
1. **SymPy Reference**: Mathematical correctness verification
2. **Python Fractions**: Built-in library comparison  
3. **Cross-Implementation**: Multiple test approaches validate same behavior

## Dependencies

### Required Packages
```bash
pip install hypothesis sympy pytest
```

### Optional Packages
- `pytest-xdist`: Parallel test execution
- `pytest-cov`: Coverage reporting
- `pytest-benchmark`: Performance benchmarking

## Architecture

### Test Organization
```
tests/
├── test_add_fractions.py          # Original unit tests
├── test_add_fractions_property.py # Property-based tests  
├── test_comprehensive.py          # Integration tests
├── conftest.py                    # Pytest configuration
└── README.md                      # This file
```

### Key Classes
- `TestAddFractionsProperties`: Core property-based tests
- `TestSymPyEquivalenceSuite`: SymPy reference implementation tests
- `TestIntegrationSuite`: Cross-validation tests
- `TestCoverageAnalysis`: Boundary value and equivalence class tests

### Utilities
- `fraction_tuple()`: Hypothesis strategy for generating valid fractions
- `canonical_form()`: Reference implementation for fraction normalization
- `sympy_add_fractions()`: Reference implementation using SymPy

## Performance Characteristics

### Test Execution Times
- **Original Tests**: ~0.01s (7 tests)
- **Property Tests (quick)**: ~0.1-0.2s per test (10 examples each)
- **SymPy Equivalence**: ~0.1s (comprehensive known cases)
- **Integration Tests**: ~0.1s (performance and validation)

### Memory Usage
- **Minimal**: Tests designed for low memory footprint
- **No Leaks**: Memory leak detection included
- **Scalable**: Handles large number generation without overflow

## Extending the Test Suite

### Adding New Property Tests
```python
@given(fraction_tuple(), fraction_tuple())
def test_new_property(self, a, b):
    result = add_fractions(a, b)
    # Assert property holds
    assert property_check(result, a, b)
```

### Adding New Edge Cases
```python
def test_specific_edge_case(self):
    result = add_fractions((edge_case_a), (edge_case_b))
    expected = calculate_expected(edge_case_a, edge_case_b)
    assert result == expected
```

### Custom Hypothesis Strategies
```python
@composite
def custom_fraction_strategy(draw):
    # Define custom generation logic
    return (numerator, denominator)
```

## Integration with CI/CD

### Automated Testing
```yaml
# GitHub Actions example
- name: Run Tests
  run: |
    PYTHONPATH=. python -m pytest tests/ --hyp-profile=quick -v
```

### Test Reporting
- **JSON Output**: `.pytest_results.json` for programmatic analysis
- **Coverage Reports**: Integration with coverage tools
- **Performance Metrics**: Benchmark tracking over time

---

**Last Updated**: 2025-01-19  
**Framework**: Hypothesis 6.137.1, SymPy 1.14.0, pytest 8.4.1  
**Python Version**: 3.13.2+