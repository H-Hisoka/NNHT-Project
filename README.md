# NNHT-Project

## Hướng dẫn sử dụng giao diện

### 1. Mở chương trình

Cần có Python 3 kèm Tkinter. Mở terminal trong thư mục gốc của dự án (nơi có `main.py`) và chạy lệnh dưới đây.

```bash
python main.py
```

Bạn cũng có thể mở giao diện bằng `python -m ui`. Nếu Python báo lỗi liên quan đến Tkinter, chạy `python -m tkinter` để kiểm tra bản Python đang dùng có mở được cửa sổ Tk hay không.

### 2. Nhập và chuyển đổi văn phạm

1. Ở khung **Văn phạm G₁** bên trái, chọn một mục trong **Ví dụ mẫu** để nạp và chuyển đổi tự động.
2. Để nhập bài riêng, sửa ô **Luật sinh**. Viết một luật trên mỗi dòng, dùng `->` hoặc `→` để ngăn hai vế, dấu `|` để tách các lựa chọn và `ε` cho vế phải rỗng. Vế trái là một biến viết hoa, chẳng hạn `S`, `A` hoặc `A1`. Biến ở vế trái của dòng đầu tiên là biến bắt đầu. Văn phạm có thể tuyến tính phải hoặc tuyến tính trái.
3. Nhấn **Chuyển đổi văn phạm** (hoặc `Ctrl+Enter`). Sau mỗi lần sửa G₁, chuyển đổi lại để cập nhật các tab. Nếu nhập sai, đọc thông báo bên dưới nút, sửa luật được chỉ ra rồi thử lại.

Ví dụ sau sinh các chuỗi kết thúc bằng `ab`.

```text
S -> aS | bS | aA
A -> b
```

### 3. Dùng các tab

| Tab | Cách dùng |
| --- | --- |
| **Ôtômát** | Chọn **NFA**, **DFA** hoặc **DFA đầy đủ** để xem đồ thị và bảng chuyển. Mũi tên từ ngoài chỉ trạng thái bắt đầu, vòng kép chỉ trạng thái chấp nhận. Trong bảng, ô ở hàng trạng thái và cột ký hiệu liệt kê các trạng thái đích. Dấu `—` là ô không có chuyển tiếp. **DFA đầy đủ** bổ sung trạng thái chết nếu còn thiếu chuyển tiếp. |
| **Chuyển đổi** | Chọn **Văn phạm → NFA → DFA** để xem luật sau chuẩn hóa và các bước chuyển đổi. Để chuyển ngược, chọn ôtômát cần dùng ở tab **Ôtômát**, rồi chọn **Ôtômát đang chọn → Văn phạm** để xem luật tuyến tính phải và tuyến tính trái tương đương. |
| **Mô phỏng** | Nhập chuỗi rồi nhấn **Mô phỏng** hoặc `Enter`. Chương trình hiển thị tập trạng thái của NFA sau từng ký hiệu và một đường đi chấp nhận nếu có. Để thử chuỗi rỗng, để trống ô nhập hoặc gõ `ε`. |
| **Ngôn ngữ** | Xem kết quả **Rỗng**, **Hữu hạn** hoặc **Vô hạn**. Nhập **Độ dài tối đa** từ 0 đến 12 rồi nhấn **Sinh chuỗi** để xem các chuỗi và dẫn xuất tương ứng. Nếu chương trình báo quá nhiều chuỗi ứng viên, hãy giảm độ dài. |
| **So sánh** | Nhập văn phạm thứ hai vào **Văn phạm G₂** theo cùng cú pháp, rồi nhấn **So sánh với G₁**. Nếu hai ngôn ngữ khác nhau, kết quả hiển thị phản ví dụ ngắn nhất và cho biết văn phạm nào chấp nhận chuỗi đó. |
| **Kiểm thử** | Nhấn **Chạy kiểm thử** để xem kết quả của từng nhóm đối chiếu. Bộ kiểm thử dùng các văn phạm mẫu và đầu vào sai, độc lập với văn phạm đang nhập. |

### 4. Thử một lượt từ đầu đến cuối

1. Chọn ví dụ **Kết thúc bằng ab**. Trong tab **Ôtômát**, lần lượt xem **NFA** và **DFA**.
2. Trong tab **Mô phỏng**, thử `aab` để xem kết quả **Chấp nhận**, rồi thử `ba` để xem kết quả **Từ chối**.
3. Trong tab **Ngôn ngữ**, đặt độ dài tối đa là `3` và nhấn **Sinh chuỗi**. Kết quả gồm `ab`, `aab` và `bab`.
4. Trong tab **So sánh**, nhập `S -> aS | b` cho G₂ và nhấn **So sánh với G₁**. Phản ví dụ ngắn nhất là `b`, được G₂ chấp nhận.
5. Mở tab **Kiểm thử** và nhấn **Chạy kiểm thử** để xem tổng số nhóm đạt.

Bạn có thể chạy kịch bản mẫu bằng `python demo.py` hoặc chạy riêng bộ đối chiếu bằng `python -m verification.cross_checks`.

## Rules
AE phải push lên nhánh riêng của mình trước khi mình merge vào `main` cho AE.
AE có thể push nhánh của mình, còn nhánh `main` phải tạo Pull Request và được review trước khi merge.

## Lần đầu mang code về và push code lên
Tạo folder chứa
Nhảy vào folder
git clone <url_github>
Nhảy vào folder
git pull origin main
git checkout -b <ten_nhanh_phu_moi>
git add .
git commit -m "first commit"
git push -u origin <ten_nhanh_phu_cua_minh>

## Làm sao để lấy code sau khi 1 người làm xong
Người A làm xong phần đầu, push code lên nhánh riêng, và tạo Pull Request.
Khang sẽ review và merge nó vào `main`.
Người B tiếp tục làm thì lên local, nhảy qua nhánh `main`, `git pull origin main` về, sau đó nhảy qua nhánh phụ để làm tiếp và `git merge main`.

## Và làm tiếp
Đang ở nhánh phụ:
git checkout main
git pull origin main
git checkout <nhánh_phụ>
git merge main

## Để push code của mình lên
Đang ở nhánh phụ:
git add <đúng_folder>
git commit -m "comment gì đó"
git push -u origin <ten_nhanh_phu> (lần đầu)
git push (lần sau)
