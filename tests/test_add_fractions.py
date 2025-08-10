from solution import add_fractions
from math import gcd

def norm(fr):
    n, d = fr
    g = gcd(abs(n), abs(d))
    n //= g; d //= g
    if d < 0:
        n = -n; d = -d
    return (n, d)

def test_simple():
    assert add_fractions((1, 2), (1, 3)) == (5, 6)

def test_reduce():
    assert add_fractions((1, 4), (1, 4)) == (1, 2)

def test_negatives():
    assert add_fractions((1, -2), (1, 2)) == (0, 1)

def test_improper():
    assert add_fractions((7, 5), (8, 5)) == (3, 1)

# ADV Challenge: Edge cases targeting implementation weaknesses
def test_edge_large_denominators():
    """Test large denominators that could cause integer overflow in multiplication"""
    # Large denominators that multiply to near integer overflow
    large_a = (1, 1000000)
    large_b = (1, 999999) 
    result = add_fractions(large_a, large_b)
    expected = norm((999999 + 1000000, 1000000 * 999999))
    assert result == expected

def test_edge_negative_denominator_canonical():
    """Test negative denominator normalization with complex reduction"""
    # Negative denominator should be normalized to positive
    # This tests both negative handling AND reduction in one case
    a = (6, -8)  # Should normalize to (-3, 4)
    b = (9, -12) # Should normalize to (-3, 4) 
    result = add_fractions(a, b)
    expected = (-3, 2)  # (-3/4) + (-3/4) = -6/4 = -3/2
    assert result == expected

def test_edge_zero_numerator_with_negatives():
    """Test zero result with negative fractions that should reduce properly"""
    # Test case where result numerator is zero but involves negative denominators
    a = (3, -4)   # -3/4
    b = (-9, -12) # +3/4 (double negative)
    result = add_fractions(a, b)
    expected = (0, 1)  # Should be exactly (0, 1) regardless of denominator complexity
    assert result == expected