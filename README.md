# STLab03 — Unit Testing & Assertions (EduParking)

[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)](https://www.python.org/)
[![Test Suite v1](https://img.shields.io/badge/v1%20(buggy)-58%20PASS%20%7C%204%20FAIL%20(93.5%25)-red)](stlab03_work/reports/v1/dashboard.html)
[![Test Suite v2](https://img.shields.io/badge/v2%20(fixed)-62%20PASS%20%7C%200%20FAIL%20(100%25)-brightgreen)](stlab03_work/reports/v2/dashboard.html)
[![Code Coverage](https://img.shields.io/badge/coverage-line%20100%25%20%7C%20branch%20100%25-brightgreen)](stlab03_work/reports/v2/coverage.json)
[![Mutation Score](https://img.shields.io/badge/mutants-6%2F6%20killed%20(100%25)-success)](23110131_LeThiNgocAnh_STLab03.ipynb)

Dự án thực hành kiểm thử đơn vị tự động (**Unit Testing & Assertions**) với `pytest` cho hệ thống quản lý bãi giữ xe trong bộ nhớ **EduParking** thuộc học phần **Kiểm thử Phần mềm (Software Testing — STLab03)**.

---

## 1. Thông tin Sinh viên & Dự án
* **Sinh viên thực hiện:** Lê Thị Ngọc Anh
* **Mã số sinh viên (MSSV):** 23110131
* **Hệ thống kiểm thử (SUT):** EduParking (`stlab03_work/parking_app.py`; bản gốc v1 trước khi sửa được lưu tại `stlab03_work/parking_app_v1.py`)
* **Notebook thực thi:** `23110131_LeThiNgocAnh_STLab03.ipynb`
* **Báo cáo PDF chính thức:** `Tex/23110131_LeThiNgocAnh_STLab03.pdf`

---

## 2. Danh mục 12 Requirements (`EduParking`)

Bộ kiểm thử gồm **62 test cases** (`test_functions.py`: 41 tests; `test_parking.py`: 21 tests), phân bổ theo tiền tố hàm trong `test_report.py` gồm **24 positive**, **26 negative**, **12 edge** (cùng 8 hàm sử dụng `@pytest.mark.parametrize`):

| Req ID | Hàm / Lớp kiểm thử | Mô tả Acceptance Criterion | Số Test Cases |
| :---: | :--- | :--- | :---: |
| **REQ-01** | `is_valid_plate(plate)` | Biển số đúng dạng `NNL-NNNNN` (2 số, 1 chữ hoa, gạch nối, 5 số), ví dụ `59A-12345`. | 10 |
| **REQ-02** | `parked_hours(time_in, time_out)` | Giờ gửi làm tròn LÊN theo giờ, tối thiểu 1 giờ; đúng 60 phút tính 1 giờ; giờ ra < giờ vào báo `INVALID_TIME`. | 5 |
| **REQ-03** | `parking_fee("MOTORBIKE", hours)` | `MOTORBIKE`: 5.000đ cho 4 giờ đầu, thêm 2.000đ/giờ, tối đa 30.000đ; số giờ `< 1` báo `INVALID_HOURS`. | 10 |
| **REQ-04** | `parking_fee("CAR", hours)` & `check_in` | `CAR`: 20.000đ cho 2 giờ đầu, thêm 10.000đ/giờ, tối đa 200.000đ; loại xe khác báo `INVALID_VEHICLE` (cả khi check-in). | 10 |
| **REQ-05** | `occupancy_rate(occupied, capacity)` | Tỉ lệ lấp đầy = `số xe / sức chứa × 100`; sức chứa `<= 0` báo `INVALID_CAPACITY`. | 6 |
| **REQ-06** | `ParkingLot.can_enter(plate)` | Được vào khi biển số hợp lệ, không trong danh sách đen, nợ DƯỚI 100.000đ; ngược lại `check_in` báo `NOT_ALLOWED`. | 8 |
| **REQ-07** | `ParkingLot.check_in` | Check-in thành công: ghi nhận xe, số xe trong bãi tăng 1. | 3 |
| **REQ-08** | `ParkingLot.check_in` | Bãi đầy báo `LOT_FULL`; dữ liệu không đổi. | 2 |
| **REQ-09** | `ParkingLot.check_in` | Xe đang ở trong bãi check-in lại báo `ALREADY_INSIDE`; số xe không đổi. | 2 |
| **REQ-10** | `ParkingLot.check_out` | Check-out: trả về phí, số xe giảm 1, xóa xe khỏi bãi, doanh thu CỘNG DỒN. | 2 |
| **REQ-11** | `ParkingLot.check_out` | Check-out xe không có trong bãi báo `NOT_INSIDE`. | 2 |
| **REQ-12** | `ParkingLot.check_out` | Mất vé (`lost_ticket=True`): cộng phụ thu 50.000đ vào phí VÀ vào doanh thu. | 2 |
| **TỔNG** | **12 Requirements** | **Bao phủ 12/12 REQ (0 UNMAPPED)** | **62 Tests** |

---

## 3. Cấu trúc Thư mục Dự án

```text
Lab03/
├── stlab03_work/
│   ├── parking_app.py           # Ứng dụng EduParking v2 (đã sửa 4 lỗi)
│   ├── parking_app_v1.py        # Bản lưu ứng dụng v1 (chưa sửa, dùng đối chiếu bằng chứng)
│   ├── test_functions.py        # 41 unit test cho hàm thuần (REQ-01 -> REQ-05)
│   ├── test_parking.py          # 21 unit test cho lớp ParkingLot dùng setup_method (REQ-06 -> REQ-12)
│   ├── test_report.py           # Script chạy pytest và xuất XML, CSV, Excel, HTML, biểu đồ PNG
│   ├── test_first.py            # Demo unit test đầu tiên theo chuẩn AAA
│   ├── demo_fail.py             # Demo đọc thông báo FAIL khi expected cố tình sai
│   ├── demo_isolation.py        # Demo mất test isolation khi dùng chung state
│   ├── demo_coverage.py         # Demo coverage cao nhưng thiếu assertion
│   └── reports/
│       ├── v1/                  # Kết quả chạy trên v1 (58 PASS | 4 FAIL)
│       │   ├── dashboard.html
│       │   ├── pytest_report.html
│       │   ├── test_report.xlsx
│       │   ├── test_execution.csv
│       │   ├── junit.xml
│       │   ├── coverage.json
│       │   ├── pytest_log.txt
│       │   └── chart.png
│       └── v2/                  # Kết quả regression trên v2 (62 PASS | 0 FAIL)
│           ├── dashboard.html
│           ├── pytest_report.html
│           ├── test_report.xlsx
│           ├── test_execution.csv
│           ├── junit.xml
│           ├── coverage.json
│           ├── pytest_log.txt
│           └── chart.png
├── Tex/
│   ├── images/                  # Ảnh chụp bằng chứng thực thi (E01..E12, I2-2_*)
│   ├── 23110131_LeThiNgocAnh_STLab03.tex
│   └── 23110131_LeThiNgocAnh_STLab03.pdf
├── 23110131_LeThiNgocAnh_STLab03.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 4. Hướng dẫn Cài đặt & Chạy lại từ Môi trường Sạch

### 4.1. Yêu cầu hệ thống
* Python 3.10 trở lên (đã kiểm thử trên Python 3.13.9)
* Git

### 4.2. Cài đặt thư viện phụ thuộc
Mở Terminal / PowerShell tại thư mục gốc dự án và chạy:
```bash
pip install -r requirements.txt
```

### 4.3. Chạy bộ Unit Test bằng dòng lệnh (`pytest`)
Di chuyển vào thư mục `stlab03_work` và chạy toàn bộ 62 test:
```bash
cd stlab03_work
python -m pytest -v -p no:cacheprovider test_functions.py test_parking.py
```

Chạy kèm thống kê **Line & Branch Coverage** trên `parking_app.py`:
```bash
python -m pytest -p no:cacheprovider --cov=parking_app --cov-branch --cov-report=term-missing test_functions.py test_parking.py
```

Xuất lại bộ Test Report (`reports/v2`) từ Python:
```bash
python -c "from test_report import build_report; build_report('EduParking v2', 'parking_app', ['test_functions.py', 'test_parking.py'], {f'REQ-{i:02d}': f'REQ-{i:02d}' for i in range(1, 13)}, 'reports/recheck')"
```

### 4.4. Chạy trên Jupyter Notebook / Google Colab
Mở `23110131_LeThiNgocAnh_STLab03.ipynb` và chạy tuần tự các cell từ trên xuống (**Run All**) để tái tạo toàn bộ quá trình: khởi tạo `v1` $\rightarrow$ chạy test phát hiện 4 defects & xuất `reports/v1` $\rightarrow$ sửa thành `v2` & regression `reports/v2` $\rightarrow$ chạy kiểm tra 6 mutants.

---

## 5. Kết quả Thực thi: So sánh `v1` vs `v2`

| Chỉ số | v1 (trước fix) | v2 (sau fix) | Ghi chú |
| :--- | :---: | :---: | :--- |
| **Executed** | 62 | 62 | Chạy cùng nguyên bộ test (không sửa expected để tăng PASS) |
| **PASS** | 58 | **62** | Khắc phục đủ 4 test bị FAIL |
| **FAIL** | 4 | **0** | Không còn defect nào mở |
| **BLOCKED** | 0 | 0 | Không có test skip hay lỗi `setup_method` |
| **Pass Rate** | 93.5% | **100.0%** | +6.5% |
| **REQ Covered** | 12/12 | **12/12** | Đủ 12 REQ, 0 `UNMAPPED` |
| **Line Coverage** | 100.0% (56/56) | **100.0%** (56/56) | `v1` đã 100% coverage nhưng vẫn sót 4 lỗi logic |
| **Branch Coverage** | 100.0% (20/20) | **100.0%** (20/20) | Toàn bộ 20 nhánh rẽ đều được kiểm thử |

---

## 6. Tóm tắt 4 Defects phát hiện trên `v1`

| Defect ID | Trace (Test ID / REQ) | Nguyên nhân gốc rễ (`parking_app_v1.py`) | Cách sửa (`parking_app.py` v2) |
| :---: | :--- | :--- | :--- |
| **DEF-01** | `TC-013` / **REQ-02** | Dòng 20: `return minutes // 60 + 1` khiến đúng 60 phút thành 2 giờ | Sửa thành `return max(1, (minutes + 59) // 60)` |
| **DEF-02** | `TC-047` / **REQ-06** | Dòng 52: dùng `<= DEBT_LIMIT` cho phép xe nợ đúng 100.000đ vào bãi | Sửa thành `< DEBT_LIMIT` |
| **DEF-03** | `TC-056` / **REQ-09** | Dòng 61–63: tăng `self.occupied += 1` trước khi kiểm `ALREADY_INSIDE` | Kiểm tra `if plate in self.inside:` trước rồi mới tăng `occupied` |
| **DEF-04** | `TC-062` / **REQ-12** | Dòng 71–73: cộng `self.revenue += fee` trước khi cộng `LOST_TICKET` | Cộng `if lost_ticket: fee += LOST_TICKET` trước khi cộng vào `revenue` |

---

## 7. Mutation Testing trên `v2`

| ID | Mô tả Mutant | Kết quả | Tình trạng |
| :---: | :--- | :--- | :---: |
| **M1** | Đơn giá giờ thêm xe máy `2.000` $\rightarrow$ `3.000` | `3 failed, 59 passed in 0.16s` | **Killed** |
| **M2** | Bỏ mức trần phí gửi xe (`return fee`) | `3 failed, 59 passed in 0.16s` | **Killed** |
| **M3** | Sức chứa `0` không báo lỗi (`if capacity < 0:`) | `1 failed, 61 passed in 0.18s` | **Killed** |
| **M4** | Báo bãi đầy sớm 1 chỗ (`self.capacity - 1`) | `2 failed, 60 passed in 0.17s` | **Killed** |
| **M5** | Mất vé nhưng không cộng phụ thu `50k` (`pass`) | `1 failed, 61 passed in 0.15s` | **Killed** |
| **M6** | Check-out trừ nhầm `2` xe (`self.occupied -= 2`) | `2 failed, 60 passed in 0.16s` | **Killed** |
| **Tổng** | **Mutation Score** | **6/6 mutants** | **100% Killed** |
