# Regular Grammar & Finite Automata

**Đồ án môn học: Lý thuyết ôtômát và ngôn ngữ hình thức**

## 1. Giới thiệu

Dự án xây dựng một phần mềm hỗ trợ phân tích và xử lý văn phạm chính quy, đồng thời mô phỏng các phép chuyển đổi giữa văn phạm và ôtômát hữu hạn.

Phần mềm cho phép người dùng nhập văn phạm, kiểm tra tính hợp lệ, chuẩn hóa văn phạm và thực hiện các thuật toán chuyển đổi. Bên cạnh đó, hệ thống hỗ trợ mô phỏng quá trình xử lý chuỗi, hiển thị đường đi qua các trạng thái và phân tích một số tính chất của ngôn ngữ được biểu diễn.

Mục tiêu của dự án là trực quan hóa các kiến thức về văn phạm hình thức và ôtômát hữu hạn, giúp người học hiểu rõ hơn cách các mô hình này hoạt động và mối quan hệ giữa chúng.

## 2. Chức năng chính

### 2.1. Xử lý văn phạm
- Nhập và phân tích văn phạm từ dữ liệu người dùng.
- Kiểm tra cú pháp và tính hợp lệ của văn phạm.
- Phân loại văn phạm.
- Chuẩn hóa văn phạm tuyến tính phải.
- Xây dựng các cấu trúc dữ liệu phục vụ xử lý.

### 2.2. Chuyển đổi văn phạm và ôtômát
- Chuyển văn phạm chính quy sang NFA.
- Chuyển NFA sang DFA bằng thuật toán tập con.
- Chuyển FA sang văn phạm tuyến tính phải hoặc tuyến tính trái.
- Bổ sung trạng thái chết khi cần thiết.
- Hiển thị bảng chuyển trạng thái.

### 2.3. Mô phỏng và phân tích ngôn ngữ
- Kiểm tra chuỗi được ôtômát chấp nhận hoặc từ chối.
- Mô phỏng quá trình đọc chuỗi.
- Truy vết đường đi qua các trạng thái.
- Sinh chuỗi từ văn phạm với độ dài giới hạn.
- Kiểm tra tính rỗng của ngôn ngữ.
- Phân tích tính hữu hạn và vô hạn của ngôn ngữ.
- Kiểm tra tính tương đương giữa hai ôtômát.

### 2.4. Giao diện và kiểm thử
- Giao diện đồ họa sử dụng Tkinter.
- Hiển thị đồ thị ôtômát.
- Hiển thị bảng chuyển trạng thái.
- Cung cấp các ví dụ minh họa.
- Kiểm thử và đối chiếu kết quả giữa các thuật toán.

## 3. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình chính |
| Tkinter | Xây dựng giao diện |
| Graphviz / thư viện vẽ đồ thị (nếu sử dụng) | Trực quan hóa ôtômát |
| Pytest (nếu sử dụng) | Kiểm thử chương trình |

## 4. Cài đặt và sử dụng

### Yêu cầu
- Python 3.10 trở lên.
- Các thư viện phụ thuộc được khai báo trong `requirements.txt`.

### Bước 1: Clone repository

```bash
git clone <REPOSITORY_URL>
cd <PROJECT_FOLDER>
```

### Bước 2: Tạo môi trường ảo

```bash
python -m venv venv
```

Kích hoạt môi trường ảo:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### Bước 3: Cài đặt thư viện

```bash
pip install -r requirements.txt
```

### Bước 4: Khởi chạy chương trình

```bash
python main.py
```

## 5. Quy trình hoạt động

```text
Nhập văn phạm
      |
      v
Phân tích và kiểm tra
      |
      v
Chuẩn hóa văn phạm
      |
      v
Chuyển đổi Grammar → NFA
      |
      v
Chuyển đổi NFA → DFA
      |
      v
Mô phỏng và kiểm tra chuỗi
      |
      v
Phân tích ngôn ngữ
      |
      v
Hiển thị kết quả
```
