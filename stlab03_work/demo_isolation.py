from datetime import datetime
from parking_app import ParkingLot

lot = ParkingLot(capacity=2)
TIME_IN = datetime(2026, 1, 1, 8, 0)


def test_check_in_increases_occupied():
    # Test 1: Cho xe vào bãi -> làm thay đổi state (occupied tăng từ 0 lên 1)
    lot.check_in("59A-11111", "CAR", TIME_IN)
    assert lot.occupied == 1

def test_new_lot_starts_empty():
    # Test 2: Kỳ vọng bãi xe mới phải trống (occupied = 0)
    # - Chạy riêng một mình: PASS
    # - Chạy sau test 1: BỊ FAIL vì đã có 1 xe đỗ trước đó!
    assert lot.occupied == 0, f"Bãi xe không trống! occupied = {lot.occupied}"
