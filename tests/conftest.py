"""
Pytest configuration and fixtures for the add_fractions test suite.
"""
import pytest
from hypothesis import settings, Verbosity

# Configure Hypothesis for this project
settings.register_profile("default", max_examples=100, deadline=2000)  # 2 second deadline
settings.register_profile("quick", max_examples=10, deadline=1000)     # Quick profile for CI
settings.register_profile("thorough", max_examples=1000, deadline=10000) # Thorough profile
settings.register_profile("debug", max_examples=10, verbosity=Verbosity.verbose)

# Load the default profile
settings.load_profile("default")

def pytest_addoption(parser):
    """Add command line options for test configuration."""
    parser.addoption(
        "--hyp-profile",
        action="store",
        default="default",
        help="Hypothesis profile to use: default, quick, thorough, debug"
    )
    parser.addoption(
        "--run-slow",
        action="store_true",
        default=False,
        help="Run slow tests"
    )

def pytest_configure(config):
    """Configure pytest based on command line options."""
    profile = config.getoption("--hyp-profile")
    if profile in ["default", "quick", "thorough", "debug"]:
        settings.load_profile(profile)
    
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )

def pytest_collection_modifyitems(config, items):
    """Modify test collection based on markers and options."""
    if not config.getoption("--run-slow"):
        skip_slow = pytest.mark.skip(reason="need --run-slow option to run")
        for item in items:
            if "slow" in item.keywords:
                item.add_marker(skip_slow)

@pytest.fixture
def fraction_examples():
    """Provide common fraction examples for testing."""
    return [
        # Basic fractions
        (1, 2), (1, 3), (2, 3), (3, 4), (5, 6),
        
        # Negative fractions
        (-1, 2), (1, -3), (-2, -3),
        
        # Zero
        (0, 1), (0, 5),
        
        # Improper fractions
        (5, 3), (7, 2), (11, 4),
        
        # Large numbers
        (999, 1000), (123, 456),
        
        # Fractions needing reduction
        (2, 4), (3, 6), (4, 8), (6, 9)
    ]

@pytest.fixture
def canonical_form():
    """Provide the canonical form function for testing."""
    def _canonical_form(numerator, denominator):
        """Convert fraction to canonical form."""
        import math
        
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
    
    return _canonical_form