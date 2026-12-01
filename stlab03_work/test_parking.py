from datetime import datetime
import pytest
from parking_app import ParkingLot, DEBT_LIMIT, LOST_TICKET


class ParkingCase:
    """Tạo bãi xe mới ở mỗi TEST"""

    def setup_method(self):
        print("setup_method")
        self.lot = ParkingLot(capacity=3)
        self.plate_moto = "59A-12345"
        self.plate_car = "51B-99999"
        self.time_in = datetime(2026, 1, 1, 8, 0)
        self.time_out = datetime(2026, 1, 1, 10, 0) 

# REQ-06: Được vào khi: biển số hợp lệ, không trong danh sách đen, nợ DƯỚI 100.000đ; ngược lại check-in báo NOT_ALLOWED
class TestReq06_CanEnter(ParkingCase):
    def test_positive_eligible_vehicle_can_enter(self):
        # Biển số chuẩn, không blacklist, không nợ -> OK
        assert self.lot.can_enter(self.plate_moto) is True

    def test_negative_invalid_plate_cannot_enter(self):
        assert self.lot.can_enter("INVALID_PLATE") is False

    def test_negative_blacklisted_vehicle_cannot_enter(self):
        self.lot.blacklist.add(self.plate_moto)
        assert self.lot.can_enter(self.plate_moto) is False

    @pytest.mark.parametrize("debt, expected", [
        (0, True),          # Không nợ -> Được vào
        (99_999, True),     # Nợ 99.999đ (dưới 100k) -> Được vào
        (100_000, False),   # Nợ ĐÚNG 100k (không thỏa "dưới 100k") -> Không được vào
        (150_000, False),   # Nợ quá 100k -> KHÔNG được vào
    ])

    def test_edge_debt_limit(self, debt, expected):
        self.lot.debts[self.plate_moto] = debt
        # Luật: Nợ dưới 100k (< 100_000). Nếu bằng 100k thì False
        assert self.lot.can_enter(self.plate_moto) is expected

    def test_negative_check_in_not_allowed_raises_error(self):
        self.lot.blacklist.add(self.plate_moto)
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)


# REQ-07: Check-in thành công: ghi nhận xe, số xe trong bãi tăng 1
class TestReq07_CheckIn(ParkingCase):
    def test_positive_check_in_first_vehicle(self):
        # Act
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        # Assert: số xe tăng 1, xe có trong danh sách inside
        assert self.lot.occupied == 1
        assert self.plate_moto in self.lot.inside
        assert self.lot.inside[self.plate_moto] == ("MOTORBIKE", self.time_in)

    def test_positive_check_in_multiple_vehicles(self):
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        self.lot.check_in(self.plate_car, "CAR", self.time_in)
        assert self.lot.occupied == 2
        assert self.plate_car in self.lot.inside

    def test_negative_check_in_invalid_vehicle(self):
        # REQ-04: Xe lạ (TRUCK) check-in phải báo lỗi INVALID_VEHICLE
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(self.plate_moto, "TRUCK", self.time_in)


# REQ-08: Bãi đầy báo LOT_FULL; dữ liệu không đổi
class TestReq08_LotFull(ParkingCase):
    def test_edge_fill_up_to_capacity(self):
        # Capacity=3, nạp đúng 3 xe -> Đủ, Không lỗi
        self.lot.check_in("59A-00001", "MOTORBIKE", self.time_in)
        self.lot.check_in("59A-00002", "MOTORBIKE", self.time_in)
        self.lot.check_in("59A-00003", "MOTORBIKE", self.time_in)
        assert self.lot.occupied == 3

    def test_negative_lot_full_raises_error_and_preserves_state(self):
        # Bãi đầy 3 xe
        self.lot.check_in("59A-00001", "MOTORBIKE", self.time_in)
        self.lot.check_in("59A-00002", "MOTORBIKE", self.time_in)
        self.lot.check_in("59A-00003", "MOTORBIKE", self.time_in)
        # Xe thứ 4 vào -> Lỗi LOT_FULL
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)

        # Kiểm tra state: số xe không đổi, xe thứ 4 không lưu vào inside
        assert self.lot.occupied == 3
        assert self.plate_moto not in self.lot.inside


# REQ-09: Xe đang ở trong bãi check-in lại báo ALREADY_INSIDE; số xe không đổi
class TestReq09_AlreadyInside(ParkingCase):
    def test_negative_already_inside_raises_error(self):
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        # Check-in lại đúng xe đó -> Báo ALREADY_INSIDE
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)

    def test_edge_already_inside_preserves_occupied_state(self):
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        try:
            self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        except ValueError:
            pass
        assert self.lot.occupied == 1


# REQ-10: Check-out: trả về phí, số xe giảm 1, xóa xe khỏi bãi, doanh thu CỘNG DỒN
class TestReq10_CheckOut(ParkingCase):
    def test_positive_check_out_success(self):
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        # Act
        fee = self.lot.check_out(self.plate_moto, self.time_out)
        # Assert: phí xe máy 2h = 5.000đ
        assert fee == 5_000
        assert self.lot.occupied == 0
        assert self.plate_moto not in self.lot.inside
        assert self.lot.revenue == 5_000

    def test_positive_revenue_accumulates(self):
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        self.lot.check_in(self.plate_car, "CAR", self.time_in)
        fee1 = self.lot.check_out(self.plate_moto, self.time_out)  # 5.000đ
        fee2 = self.lot.check_out(self.plate_car, self.time_out)   # 2h car = 20.000đ
        assert self.lot.occupied == 0
        assert self.lot.revenue == fee1 + fee2  # 25.000đ


# REQ-11: Check-out xe không có trong bãi báo NOT_INSIDE
class TestReq11_NotInside(ParkingCase):
    def test_negative_checkout_never_entered(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("59A-99999", self.time_out)

    def test_negative_checkout_already_checked_out(self):
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        self.lot.check_out(self.plate_moto, self.time_out)
        # Check-out lần 2 -> Báo NOT_INSIDE
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(self.plate_moto, self.time_out)


# REQ-12: Mất vé: cộng phụ thu 50.000đ vào phí VÀ vào doanh thu
class TestReq12_LostTicket(ParkingCase):
    def test_positive_lost_ticket_adds_to_fee(self):
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        fee = self.lot.check_out(self.plate_moto, self.time_out, lost_ticket=True)
        # Phí gốc 5.000 + phụ thu 50.000 = 55.000đ
        assert fee == 5_000 + LOST_TICKET

    def test_edge_lost_ticket_adds_to_revenue_state(self):
        self.lot.check_in(self.plate_moto, "MOTORBIKE", self.time_in)
        fee = self.lot.check_out(self.plate_moto, self.time_out, lost_ticket=True)
        # REQ-12: Phụ thu cộng dồn vào doanh thu
        assert self.lot.revenue == fee
