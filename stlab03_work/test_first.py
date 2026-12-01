from parking_app import parking_fee


def test_motorbike_3_hours_costs_5000():
    # Arrange
    vehicle = "MOTORBIKE"                 
    hours = 3    
    expected = 5000

    # Act
    actual = parking_fee(vehicle, hours)

    # Assert
    assert actual == expected
