from parking_app import parking_fee


def test_wrong_expected_fails():
    # Arrange
    vehicle = "MOTORBIKE"
    hours = 3

    # Act
    actual = parking_fee(vehicle, hours)

    # Assert cố tình sai, thực tế đúng là 5_000đ
    assert actual == 6_000
