# Kết quả chạy toàn bộ bộ kiểm thử nhiều lần liên tiếp

Lệnh: `cd kichban_tu_dong; pytest --junitxml=bao_cao/junit_lan<N>.xml`

| Lần | Bắt đầu | Thời gian (giây) | Tổng | Đạt | Không đạt | Bỏ qua |
|---|---|---|---|---|---|---|
| 1 | 09/12/2026 17:13 | 103 | 82 | 67 | 14 | 1 |
| 2 | 09/12/2026 17:15 | 107 | 82 | 67 | 14 | 1 |
| 3 | 09/12/2026 17:17 | 106 | 82 | 67 | 14 | 1 |

## Luôn không đạt ở cả 3 lần (14 bài) – do lỗi thật của website, xem BUG_REPORT.md

- `test_tc_api_08_loc_danh_muc_khong_loi_may_chu[fantasy]`
- `test_tc_api_08_loc_danh_muc_khong_loi_may_chu[horror]`
- `test_tc_cart_02_mua_ngay_khong_vao_thanh_toan`
- `test_tc_cart_04_checkout_khi_chua_dang_nhap`
- `test_tc_detail_06_bien_tren_so_luong`
- `test_tc_detail_10_moi_sach_co_gia_hop_le`
- `test_tc_filter_01_loc_theo_danh_muc[fantasy]`
- `test_tc_filter_01_loc_theo_danh_muc[horror]`
- `test_tc_filter_01_loc_theo_danh_muc[mystery]`
- `test_tc_filter_02_bam_danh_muc_o_trang_chu`
- `test_tc_home_11_nhan_giam_gia_flash_sale_dung`
- `test_tc_nav_03_link_chinh_sach_trong_popup`
- `test_tc_search_03_tim_theo_tac_gia`
- `test_tc_search_tim_theo_ten_sach[TC_SEARCH_05]`

## Lúc đạt lúc không (chưa ổn định)

- Không có

## Bỏ qua

- `test_tc_auth_11_dang_nhap_thanh_cong`: chưa đặt biến môi trường TEST_EMAIL / TEST_PASSWORD.
