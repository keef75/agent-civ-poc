def add_fractions(a, b):
    """Return the reduced sum of two proper or improper fractions.
    a, b are (num, den) tuples with den != 0 and integers.
    """
    import math
    
    num1, den1 = a
    num2, den2 = b
    
    # Find common denominator
    common_den = den1 * den2
    
    # Calculate numerator with common denominator
    result_num = num1 * den2 + num2 * den1
    
    # Reduce to lowest terms using GCD
    if result_num == 0:
        return (0, 1)
    
    gcd = math.gcd(abs(result_num), abs(common_den))
    
    reduced_num = result_num // gcd
    reduced_den = common_den // gcd
    
    # Ensure positive denominator for canonical form
    if reduced_den < 0:
        reduced_num = -reduced_num
        reduced_den = -reduced_den
    
    return (reduced_num, reduced_den)