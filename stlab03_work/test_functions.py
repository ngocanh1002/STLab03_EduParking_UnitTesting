"""Unit test cho PHẦN A (REQ-01 đến REQ-05): các hàm thuần."""
from datetime import datetime, timedelta
import pytest
from parking_app import is_valid_plate, parked_hours, parking_fee, occupancy_rate


# REQ-01: Định dạng biển số NNL-NNNNN
class TestReq01_Plates:
    @pytest.mark.parametrize("plate", [
        "59A-12345",
        "50B-00001",
        "99Z-99999"
    ])

    def test_positive_valid_plate(self,plate):
        assert is_valid_plate(plate) is True

    @pytest.mark.parametrize("plate", [
        "59A-1234",
        "59A-123456",
        "59a-13245",
        "59AB-13245",
        "59A_12345",
        "",
        "ABC-12345"
    ])
    def test_negative_invalid_plate(self, plate):
        assert is_valid_plate(plate) is False


# REQ-02: Giờ gửi làm tròn LÊN theo giờ, tối thiểu 1 giờ; đúng 60 phút tính 1 giờ; giờ ra trước giờ vào báo INVALID_TIME
class TestReq02_Hour:
    def test_positive_normal_hours(self):
        # Arrange
        t_in = datetime(2026, 1, 1, 8, 0)
        t_out = datetime(2026, 1, 1, 10, 15)  # 2h15' -> làm tròn lên 3h

        # Act & Assert
        assert parked_hours(t_in, t_out) == 3

    def test_edge_zero_minutes(self):
        # Vừa vào ra ngay (0 phút) -> tối thiểu 1 giờ
        t_in = datetime(2026, 1, 1, 8, 0)
        t_out = datetime(2026, 1, 1, 8, 0)
        assert parked_hours(t_in, t_out) == 1
    def test_edge_exactly_60_minutes(self):
        # Đúng 60 phút -> tính tròn 1 giờ 
        t_in = datetime(2026, 1, 1, 8, 0)
        t_out = datetime(2026, 1, 1, 9, 0)
        assert parked_hours(t_in, t_out) == 1
    def test_edge_61_minutes(self):
        # 61 phút -> làm tròn lên 2 giờ
        t_in = datetime(2026, 1, 1, 8, 0)
        t_out = datetime(2026, 1, 1, 9, 1)
        assert parked_hours(t_in, t_out) == 2
    def test_negative_time_out_before_time_in(self):
        # Giờ ra trước giờ vào -> Báo ValueError INVALID_TIME
        t_in = datetime(2026, 1, 1, 10, 0)
        t_out = datetime(2026, 1, 1, 9, 0)

        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(t_in, t_out)


# REQ-03: MOTORBIKE: 5.000đ cho 4 giờ đầu, thêm 2.000đ/giờ, tối đa 30.000đ; số giờ < 1 báo INVALID_HOURS
class TestReq03_MotorbikeFee:
    @pytest.mark.parametrize("hours, expected", [
        (1, 5_000),   # Edge: Giờ tối thiểu (nằm trong 4h đầu)
        (4, 5_000),   # Edge: Hết 4h đầu
        (5, 7_000),   # Edge: Bắt đầu tính thêm giờ (5.000 + 1*2.000)
        (10, 17_000), # Positive: 5.000 + 6*2.000
        (16, 29_000), # Edge: Cận dưới mức trần (5.000 + 12*2.000 = 29.000)
        (17, 30_000), # Edge: Chạm đúng mức trần (5.000 + 13*2.000 = 31.000 -> trần 30.000)
        (24, 30_000), # Positive: Vượt trần, vẫn chỉ thu 30.000
    ])
    def test_positive_and_edge_motorbike_fee(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize("invalid_hours", [0, -1, -5])
    def test_negative_invalid_hours(self, invalid_hours):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("MOTORBIKE", invalid_hours)


# REQ-04: CAR: 20.000đ cho 2 giờ đầu, thêm 10.000đ/giờ, tối đa 200.000đ; loại xe khác báo INVALID_VEHICLE (cả khi check-in)
class TestReq04_CarFee:
    @pytest.mark.parametrize("hours, expected", [
        (1, 20_000),    # Positive: Dưới 2 giờ
        (2, 20_000),    # Edge: Vừa đúng 2 giờ gói đầu
        (3, 30_000),    # Edge: Giờ thứ 3 (20.000 + 1*10.000 = 30.000)
        (19, 190_000),  # Edge: Cận dưới mức trần
        (20, 200_000),  # Edge: Chạm đúng mức trần (20.000 + 18*10.000 = 200.000)
        (30, 200_000),  # Positive: Vượt mức trần
    ])

    def test_positive_and_edge_car_fee(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    @pytest.mark.parametrize("unknown_vehicle", ["TRUCK", "WHEELCHAIR", "VAN", ""])
    def test_negative_invalid_vehicle(self, unknown_vehicle):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee(unknown_vehicle, 2)


# REQ-05: Tỉ lệ lấp đầy = số xe / sức chứa × 100; sức chứa ≤ 0 báo INVALID_CAPACITY
class TestReq05_Occupancy:
    def test_positive_normal_occupancy(self):
        # 1 xe / 3 chỗ -> 33.3333% 


        assert occupancy_rate(1, 3) == pytest.approx(33.3333, rel=1e-3)

    def test_edge_empty_lot(self):
        # Bãi trống -> 0%
        assert occupancy_rate(0, 10) == 0.0

    def test_edge_full_lot(self):
        # Bãi đầy 10/10 -> 100%
        assert occupancy_rate(10, 10) == 100.0

    @pytest.mark.parametrize("invalid_capacity", [0, -1, -10])
    def test_negative_invalid_capacity(self, invalid_capacity):
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(occupied=5, capacity=invalid_capacity)
