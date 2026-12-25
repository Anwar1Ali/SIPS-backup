import pytest

from sips.contracts import Point, Rect, Transform


def test_transform_and_its_inverse_cancel_out():
    transform = Transform(a=11.8, b=0.3, c=0.3, d=-11.8, tx=-900, ty=1200)

    result = transform.inverse().apply(transform.apply(Point(123.4, 56.7)))

    assert (result.x, result.y) == pytest.approx((123.4, 56.7))


def test_scale_ignores_rotation_and_mirroring():
    mirrored_and_rotated_by_90 = Transform(a=0, b=10, c=10, d=0, tx=5, ty=5)

    assert mirrored_and_rotated_by_90.scale == pytest.approx(10)


def test_rect_stays_valid_when_the_transform_mirrors_it():
    mirror_x = Transform(a=-1, b=0, c=0, d=1, tx=0, ty=0)

    assert mirror_x.apply_to_rect(Rect(1, 2, 3, 4)) == Rect(-3, 2, -1, 4)


def test_a_transform_that_cannot_be_undone_is_refused():
    with pytest.raises(ValueError):
        Transform(a=1, b=1, c=1, d=1, tx=0, ty=0)
