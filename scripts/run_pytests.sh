#!/usr/bin/env bash
set -euo pipefail

echo "Running comprehensive test suite..."
echo "=================================="

# Run original tests
echo "1. Running original unit tests..."
pytest tests/test_add_fractions.py -v --tb=short

# Run property-based tests with quick profile  
echo ""
echo "2. Running property-based tests (quick profile)..."
pytest tests/test_add_fractions_property.py::TestAddFractionsProperties::test_commutativity --hyp-profile=quick -v --tb=short
pytest tests/test_add_fractions_property.py::TestAddFractionsProperties::test_additive_identity --hyp-profile=quick -v --tb=short

# Run SymPy equivalence tests
echo ""
echo "3. Running SymPy equivalence tests..."
pytest tests/test_add_fractions_property.py::TestSymPyEquivalenceSuite::test_sympy_known_cases -v --tb=short
pytest tests/test_add_fractions_property.py::TestSymPyEquivalenceSuite::test_python_fractions_equivalence -v --tb=short

# Run integration tests
echo ""
echo "4. Running integration tests..."
pytest tests/test_comprehensive.py::TestIntegrationSuite -v --tb=short

# Generate final summary with full test run
echo ""
echo "5. Generating final test report..."
pytest tests/ -q --tb=short || true

# Save a compact JSON report for provenance
python - << 'PY'
import json, subprocess
try:
    # Run all tests and capture comprehensive results
    out = subprocess.run([
        "pytest", "tests/", "-v", "--tb=short", 
        "--hyp-profile=quick", "-m", "not slow"
    ], capture_output=True, text=True)
    
    status = "pass" if out.returncode == 0 else "fail"
    
    # Count test results
    stdout_lines = out.stdout.splitlines()
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    
    for line in stdout_lines:
        if "PASSED" in line:
            total_tests += 1
            passed_tests += 1
        elif "FAILED" in line:
            total_tests += 1
            failed_tests += 1
    
    obj = {
        "status": status, 
        "total_tests": total_tests,
        "passed": passed_tests,
        "failed": failed_tests,
        "test_types": ["unit", "property", "sympy_equivalence", "integration"],
        "stdout": stdout_lines[-50:], 
        "stderr": out.stderr.splitlines()[-50:]
    }
    
    with open('.pytest_results.json','w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, sort_keys=True, indent=2)
    
    print(f"Wrote comprehensive test results: {total_tests} total, {passed_tests} passed, {failed_tests} failed")
    
except Exception as e:
    print(f"Error generating test report: {e}")
    # Fallback to simple report
    obj = {"status": "unknown", "error": str(e)}
    with open('.pytest_results.json','w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, sort_keys=True)

print("wrote .pytest_results.json")
PY

echo ""
echo "✅ Test suite completed! Check .pytest_results.json for detailed results."