import pytest

from curve_rv import bonds

Y, C, N = 0.035, 0.03, 10
h = 1e-6


def test_par_bond_prices_at_100():
    assert bonds.price(0.03, 0.03, 10) == pytest.approx(100.0)


def test_yield_round_trip():
    px = bonds.price(Y, C, N)
    assert bonds.yield_to_maturity(px, C, N) == pytest.approx(Y, abs=1e-10)


def test_zero_coupon_macaulay_duration_equals_maturity():
    assert bonds.macaulay_duration(0.04, 0.0, 7) == pytest.approx(7.0)


def test_modified_duration_matches_numerical_derivative():
    fd = -(bonds.price(Y + h, C, N) - bonds.price(Y - h, C, N)) / (2 * h) / bonds.price(Y, C, N)
    assert bonds.modified_duration(Y, C, N) == pytest.approx(fd, rel=1e-6)


def test_convexity_matches_numerical_second_derivative():
    p0 = bonds.price(Y, C, N)
    fd = (bonds.price(Y + 1e-4, C, N) - 2 * p0 + bonds.price(Y - 1e-4, C, N)) / (1e-4**2) / p0
    assert bonds.convexity(Y, C, N) == pytest.approx(fd, rel=1e-5)


def test_dv01_is_one_basis_point_move():
    fd = bonds.price(Y - 0.00005, C, N) - bonds.price(Y + 0.00005, C, N)
    assert bonds.dv01(Y, C, N) == pytest.approx(fd, rel=1e-6)


def test_convexity_improves_the_duration_approximation():
    dy = 0.01  # +100 bp
    exact = bonds.price(Y + dy, C, N) / bonds.price(Y, C, N) - 1
    dur_only = -bonds.modified_duration(Y, C, N) * dy
    with_conv = bonds.price_change_approx(Y, C, N, dy)
    assert abs(with_conv - exact) < abs(dur_only - exact) / 10


def test_dv01_neutral_ratio():
    two, ten = (0.025, 0.025, 2), (0.032, 0.032, 10)
    ratio = bonds.dv01_neutral_ratio(two, ten)
    assert ratio * bonds.dv01(*two) == pytest.approx(bonds.dv01(*ten))
    assert ratio > 4  # a 10y bond carries several times the rate risk of a 2y
