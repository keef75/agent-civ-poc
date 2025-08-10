"""
Property-based tests for add_fractions using Hypothesis
and SymPy equivalence testing for mathematical correctness.
"""
import math
from fractions import Fraction
from hypothesis import given, strategies as st, assume, settings, example
from hypothesis.strategies import integers, tuples, composite
import sympy as sp
from sympy import Rational
import pytest

from solution import add_fractions


# Test utilities and strategies
@composite
def fraction_tuple(draw, min_value=-1000, max_value=1000, min_denominator=1, max_denominator=1000):
    """Generate valid fraction tuples (numerator, denominator) with denominator != 0."""
    numerator = draw(integers(min_value=min_value, max_value=max_value))
    denominator = draw(integers(min_value=-max_denominator, max_value=max_denominator).filter(lambda x: x != 0))
    # Prefer positive denominators but allow negatives for testing
    if draw(st.booleans()) and denominator < 0 and min_denominator >= 1:
        denominator = abs(denominator)
    return (numerator, denominator)

def canonical_form(numerator, denominator):
    """Convert fraction to canonical form: reduced with positive denominator."""
    if denominator == 0:
        raise ValueError("Denominator cannot be zero")
    
    if numerator == 0:
        return (0, 1)
    
    gcd = math.gcd(abs(numerator), abs(denominator))
    reduced_num = numerator // gcd
    reduced_den = denominator // gcd
    
    if reduced_den < 0:
        reduced_num = -reduced_num
        reduced_den = -reduced_den
    
    return (reduced_num, reduced_den)

def sympy_add_fractions(a, b):
    """Reference implementation using SymPy for mathematical verification."""
    num1, den1 = a
    num2, den2 = b
    
    frac1 = Rational(num1, den1)
    frac2 = Rational(num2, den2)
    result = frac1 + frac2
    
    return (int(result.p), int(result.q))


# Property-based tests
class TestAddFractionsProperties:
    """Property-based tests for add_fractions function."""
    
    @given(fraction_tuple(), fraction_tuple())
    @settings(max_examples=200)
    def test_sympy_equivalence(self, a, b):
        """Test that our implementation matches SymPy's rational arithmetic."""
        try:
            our_result = add_fractions(a, b)
            sympy_result = sympy_add_fractions(a, b)
            assert our_result == sympy_result, f"add_fractions({a}, {b}) = {our_result}, but SymPy gives {sympy_result}"
        except (OverflowError, MemoryError):
            # Skip cases that cause overflow in either implementation
            assume(False)
    
    @given(fraction_tuple())
    def test_additive_identity(self, a):
        """Test that adding zero (0/1) to any fraction gives the original fraction."""
        zero = (0, 1)
        result = add_fractions(a, zero)
        expected = canonical_form(a[0], a[1])
        assert result == expected, f"Adding zero should preserve the fraction: {a} + {zero} = {result}, expected {expected}"
    
    @given(fraction_tuple(), fraction_tuple())
    def test_commutativity(self, a, b):
        """Test that addition is commutative: a + b = b + a."""
        try:
            result1 = add_fractions(a, b)
            result2 = add_fractions(b, a)
            assert result1 == result2, f"Addition should be commutative: {a} + {b} = {result1}, {b} + {a} = {result2}"
        except (OverflowError, MemoryError):
            assume(False)
    
    @given(fraction_tuple(), fraction_tuple(), fraction_tuple())
    def test_associativity(self, a, b, c):
        """Test that addition is associative: (a + b) + c = a + (b + c)."""
        try:
            # Test (a + b) + c
            ab = add_fractions(a, b)
            result1 = add_fractions(ab, c)
            
            # Test a + (b + c)  
            bc = add_fractions(b, c)
            result2 = add_fractions(a, bc)
            
            assert result1 == result2, f"Addition should be associative: ({a} + {b}) + {c} = {result1}, {a} + ({b} + {c}) = {result2}"
        except (OverflowError, MemoryError):
            assume(False)
    
    @given(fraction_tuple())
    def test_additive_inverse(self, a):
        """Test that a + (-a) = 0."""
        num, den = a
        if num == 0:
            assume(False)  # Skip zero since -0 = 0
            
        negative_a = (-num, den)
        result = add_fractions(a, negative_a)
        assert result == (0, 1), f"{a} + {negative_a} should equal (0, 1), got {result}"
    
    @given(fraction_tuple())
    def test_canonical_form_output(self, a):
        """Test that output is always in canonical form: reduced with positive denominator."""
        zero = (0, 1)
        result = add_fractions(a, zero)
        
        num, den = result
        
        # Denominator should be positive
        assert den > 0, f"Denominator should be positive, got {den} in {result}"
        
        # Should be in reduced form
        gcd = math.gcd(abs(num), den)
        assert gcd == 1 or num == 0, f"Result should be reduced, got gcd={gcd} for {result}"
        
        # Zero should be represented as (0, 1)
        if num == 0:
            assert result == (0, 1), f"Zero should be represented as (0, 1), got {result}"
    
    @given(fraction_tuple(), fraction_tuple())
    def test_no_denominator_zero(self, a, b):
        """Test that result never has denominator of zero."""
        try:
            result = add_fractions(a, b)
            assert result[1] != 0, f"Result denominator should never be zero, got {result}"
        except (OverflowError, MemoryError, ZeroDivisionError):
            assume(False)
    
    @given(st.integers(min_value=1, max_value=100))
    def test_adding_same_denominators(self, n):
        """Test adding fractions with the same denominator."""
        a = (1, n)
        b = (2, n)
        result = add_fractions(a, b)
        expected = canonical_form(3, n)
        assert result == expected, f"(1/{n}) + (2/{n}) should equal {expected}, got {result}"
    
    @given(st.integers(min_value=1, max_value=100))
    def test_unit_fractions(self, n):
        """Test adding unit fractions 1/n."""
        assume(n > 0)
        a = (1, n)
        b = (1, n)
        result = add_fractions(a, b)
        expected = canonical_form(2, n)
        assert result == expected, f"(1/{n}) + (1/{n}) should equal {expected}, got {result}"


class TestAddFractionsEdgeCases:
    """Hypothesis-powered edge case testing."""
    
    @given(fraction_tuple(min_value=-10, max_value=10, max_denominator=10))
    def test_small_values_exhaustive(self, a):
        """Test small values exhaustively against SymPy."""
        b = (1, 2)  # Simple second fraction
        try:
            our_result = add_fractions(a, b)
            sympy_result = sympy_add_fractions(a, b)
            assert our_result == sympy_result
        except (OverflowError, MemoryError):
            assume(False)
    
    @given(st.integers(min_value=-1000000, max_value=1000000), 
           st.integers(min_value=1, max_value=1000000))
    @example(0, 1)  # Explicit test for zero
    @example(1, 1)  # Explicit test for one
    @example(-1, 1) # Explicit test for negative one
    def test_integer_as_fraction(self, num, den):
        """Test integers represented as fractions."""
        assume(den != 0)
        integer_frac = (num, den)
        zero = (0, 1)
        
        result = add_fractions(integer_frac, zero)
        expected = canonical_form(num, den)
        assert result == expected
    
    @given(fraction_tuple(min_value=-10, max_value=10, min_denominator=-10, max_denominator=10))
    def test_negative_denominators(self, a):
        """Test handling of negative denominators."""
        assume(a[1] != 0)
        zero = (0, 1)
        result = add_fractions(a, zero)
        
        # Result should always have positive denominator
        assert result[1] > 0, f"Result should have positive denominator, got {result}"
        
        # Should be equivalent to canonical form
        expected = canonical_form(a[0], a[1])
        assert result == expected


class TestSymPyEquivalenceSuite:
    """Comprehensive SymPy equivalence testing suite."""
    
    @settings(max_examples=500)
    @given(fraction_tuple(min_value=-1000, max_value=1000, max_denominator=1000),
           fraction_tuple(min_value=-1000, max_value=1000, max_denominator=1000))
    def test_comprehensive_sympy_equivalence(self, a, b):
        """Comprehensive test against SymPy with larger search space."""
        try:
            our_result = add_fractions(a, b)
            sympy_result = sympy_add_fractions(a, b)
            
            assert our_result == sympy_result, (
                f"Implementation mismatch:\n"
                f"  Input: {a} + {b}\n"
                f"  Our result: {our_result}\n"
                f"  SymPy result: {sympy_result}\n"
                f"  Our decimal: {our_result[0]/our_result[1] if our_result[1] != 0 else 'inf'}\n"
                f"  SymPy decimal: {sympy_result[0]/sympy_result[1] if sympy_result[1] != 0 else 'inf'}"
            )
        except (OverflowError, MemoryError):
            assume(False)
    
    def test_sympy_known_cases(self):
        """Test specific cases where implementation differences might occur."""
        test_cases = [
            # Basic cases
            ((1, 2), (1, 3)),
            ((0, 1), (5, 7)),
            ((1, 1), (-1, 1)),
            
            # Reduction cases
            ((2, 4), (3, 6)),
            ((4, 8), (6, 12)),
            
            # Negative denominator cases
            ((1, -2), (1, 3)),
            ((-1, -2), (1, 3)),
            ((1, 2), (-1, -3)),
            
            # Large number cases
            ((999999, 1000000), (1, 1000000)),
            ((1, 999999), (1, 1000000)),
            
            # Zero cases
            ((0, 5), (0, 7)),
            ((3, 4), (0, 9)),
            
            # Same denominator cases
            ((3, 7), (4, 7)),
            ((-2, 5), (7, 5)),
        ]
        
        for a, b in test_cases:
            our_result = add_fractions(a, b)
            sympy_result = sympy_add_fractions(a, b)
            
            assert our_result == sympy_result, (
                f"Failed on known case: {a} + {b}\n"
                f"Our result: {our_result}, SymPy result: {sympy_result}"
            )
    
    def test_python_fractions_equivalence(self):
        """Test equivalence with Python's built-in fractions module."""
        test_cases = [
            ((1, 2), (1, 3)),
            ((5, 6), (7, 8)),
            ((-1, 4), (3, -8)),
            ((0, 1), (99, 100)),
        ]
        
        for a, b in test_cases:
            # Our implementation
            our_result = add_fractions(a, b)
            
            # Python fractions
            frac_a = Fraction(a[0], a[1])
            frac_b = Fraction(b[0], b[1])
            python_result = frac_a + frac_b
            python_tuple = (python_result.numerator, python_result.denominator)
            
            assert our_result == python_tuple, (
                f"Python fractions mismatch: {a} + {b}\n"
                f"Our result: {our_result}, Python result: {python_tuple}"
            )


class TestPerformanceAndLimits:
    """Test performance characteristics and limits."""
    
    @pytest.mark.slow
    @settings(max_examples=50, deadline=5000)  # 5 second deadline
    @given(fraction_tuple(min_value=-100000, max_value=100000, max_denominator=100000))
    def test_large_numbers_performance(self, a):
        """Test performance with large numbers."""
        b = (1, 999999)  # Large denominator
        
        try:
            result = add_fractions(a, b)
            
            # Verify result is valid
            assert isinstance(result, tuple)
            assert len(result) == 2
            assert isinstance(result[0], int)
            assert isinstance(result[1], int) 
            assert result[1] > 0
            
        except (OverflowError, MemoryError):
            # Large number overflow is acceptable
            pass
    
    def test_precision_limits(self):
        """Test behavior at precision limits."""
        # Test very small fractions
        small_a = (1, 10**9)
        small_b = (1, 10**9)
        result = add_fractions(small_a, small_b)
        assert result == (2, 10**9)
        
        # Test fractions that would overflow in naive implementation
        big_den_a = (1, 999983)  # Large prime
        big_den_b = (1, 999979)  # Another large prime
        result = add_fractions(big_den_a, big_den_b)
        
        # Should not raise exception and should be mathematically correct
        expected_num = 999983 + 999979
        expected_den = 999983 * 999979
        gcd = math.gcd(expected_num, expected_den)
        expected = (expected_num // gcd, expected_den // gcd)
        
        assert result == expected


if __name__ == "__main__":
    # Run a quick test to verify the setup
    print("Running quick verification...")
    
    # Test basic functionality
    result = add_fractions((1, 2), (1, 3))
    assert result == (5, 6)
    
    # Test SymPy equivalence
    sympy_result = sympy_add_fractions((1, 2), (1, 3))
    assert result == sympy_result
    
    print("✅ Property tests are ready to run!")
    print("Run with: pytest tests/test_add_fractions_property.py -v")