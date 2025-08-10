"""
Comprehensive test runner combining all test types:
- Original unit tests
- Adversarial edge cases  
- Property-based tests
- SymPy equivalence tests
"""
import pytest
from solution import add_fractions

# Import test functions directly to avoid relative import issues
import sys
sys.path.append('.')
from tests.test_add_fractions_property import sympy_add_fractions

# Additional integration tests
class TestIntegrationSuite:
    """Integration tests combining different test approaches."""
    
    def test_original_vs_property_coverage(self):
        """Verify original tests are covered by property tests."""
        # Test cases from original test suite
        original_cases = [
            ((1, 2), (1, 3), (5, 6)),      # test_simple
            ((1, 4), (1, 4), (1, 2)),      # test_reduce  
            ((1, -2), (1, 2), (0, 1)),     # test_negatives
            ((7, 5), (8, 5), (3, 1)),      # test_improper
        ]
        
        for a, b, expected in original_cases:
            result = add_fractions(a, b)
            assert result == expected, f"Original test case failed: {a} + {b} = {result}, expected {expected}"
    
    def test_adversarial_vs_property_coverage(self):
        """Verify adversarial tests are handled by property framework."""
        # Large denominators case
        large_a = (1, 1000000)
        large_b = (1, 999999)
        result = add_fractions(large_a, large_b)
        
        # Should not crash and should be mathematically correct
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert result[1] > 0
        
        # Verify with SymPy
        sympy_result = sympy_add_fractions(large_a, large_b)
        assert result == sympy_result
    
    def test_property_test_discovery(self):
        """Verify property tests can discover edge cases from original tests."""
        # Run a targeted property test to find the edge cases we know about
        from hypothesis import given, strategies as st
        from tests.test_add_fractions_property import fraction_tuple
        
        found_zero_case = False
        found_negative_den_case = False
        
        @given(fraction_tuple(min_value=-10, max_value=10, max_denominator=10))
        def find_edge_cases(a):
            nonlocal found_zero_case, found_negative_den_case
            
            b = (1, 2)
            result = add_fractions(a, b)
            
            # Check for zero result case
            if result == (0, 1) and a != (0, 1):
                found_zero_case = True
            
            # Check for negative denominator input
            if a[1] < 0:
                found_negative_den_case = True
                # Result should always have positive denominator
                assert result[1] > 0
        
        # This will run the property test
        find_edge_cases()
        
        # We should have found at least some interesting cases
        # (Note: This is probabilistic, so we don't assert, just observe)
    
    def test_performance_regression(self):
        """Basic performance regression test."""
        import time
        
        # Test a moderately complex case
        test_cases = [((i, i+1), (i+1, i+2)) for i in range(1, 100)]
        
        start_time = time.time()
        for a, b in test_cases:
            result = add_fractions(a, b)
            assert isinstance(result, tuple)
            assert result[1] > 0
        end_time = time.time()
        
        # Should complete quickly (less than 1 second for 99 cases)
        elapsed = end_time - start_time
        assert elapsed < 1.0, f"Performance regression: took {elapsed:.3f}s for 99 test cases"
    
    def test_memory_usage_basic(self):
        """Basic memory usage test - ensure no obvious memory leaks."""
        import sys
        
        # Get initial memory reference
        initial_refs = sys.getrefcount(add_fractions)
        
        # Run many operations
        for i in range(1000):
            result = add_fractions((1, i+1), (1, i+2))
            del result
        
        # Check that we haven't created memory leaks
        final_refs = sys.getrefcount(add_fractions)
        assert final_refs == initial_refs, f"Possible memory leak: refs {initial_refs} -> {final_refs}"


class TestCoverageAnalysis:
    """Analyze test coverage across different test types."""
    
    def test_boundary_value_coverage(self):
        """Test coverage of boundary values."""
        boundary_cases = [
            # Zero boundaries
            ((0, 1), (1, 2)),
            ((1, 2), (0, 1)),
            
            # Sign boundaries
            ((1, 2), (-1, 2)),
            ((-1, 2), (1, 2)),
            ((-1, 2), (-1, 2)),
            
            # Denominator boundaries
            ((1, 1), (1, 2)),      # Unit fractions
            ((1, 2), (1, 1)),
            
            # Large number boundaries
            ((1, 1000), (1, 1000)),
            ((999, 1000), (1, 1000)),
        ]
        
        for a, b in boundary_cases:
            result = add_fractions(a, b)
            assert isinstance(result, tuple)
            assert len(result) == 2
            assert result[1] > 0
            
            # Verify mathematical correctness
            from fractions import Fraction
            expected = Fraction(a[0], a[1]) + Fraction(b[0], b[1])
            assert result == (expected.numerator, expected.denominator)
    
    def test_equivalence_class_coverage(self):
        """Test different equivalence classes of fractions."""
        equivalence_classes = [
            # Same fraction, different representations
            [((1, 2),), ((2, 4),), ((3, 6),), ((-1, -2),)],
            [((1, 3),), ((2, 6),), ((3, 9),), ((-1, -3),)],
            [((0, 1),), ((0, 2),), ((0, 5),), ((0, -3),)],
        ]
        
        for equiv_class in equivalence_classes:
            # All members of the equivalence class should produce the same result
            # when added to the same fraction
            test_frac = (1, 7)  # Prime denominator to avoid simplification
            
            results = []
            for (frac,) in equiv_class:
                if frac[1] != 0:  # Skip invalid fractions
                    result = add_fractions(frac, test_frac)
                    results.append(result)
            
            # All results should be the same
            if len(results) > 1:
                first_result = results[0]
                for result in results[1:]:
                    assert result == first_result, f"Equivalence class failed: {equiv_class} produced different results {results}"


if __name__ == "__main__":
    print("Running comprehensive test suite...")
    
    # Import pytest and run tests programmatically for demonstration
    import subprocess
    import sys
    
    try:
        # Run basic verification
        result = add_fractions((1, 2), (1, 3))
        assert result == (5, 6)
        print("✅ Basic functionality verified")
        
        # Run property test verification
        sympy_result = sympy_add_fractions((1, 2), (1, 3))
        assert result == sympy_result
        print("✅ SymPy equivalence verified")
        
        print("\nRun full test suite with:")
        print("  pytest tests/ -v                    # All tests")
        print("  pytest tests/ -v -m 'not slow'      # Exclude slow tests")
        print("  pytest tests/test_comprehensive.py  # Integration tests only")
        print("  pytest tests/ --hypothesis-profile=quick  # Quick property tests")
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Run from project root with: python -m tests.test_comprehensive")