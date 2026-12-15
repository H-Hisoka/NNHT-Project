# Regular Grammar & Finite Automata

**Đồ án môn học: Lý thuyết ôtômát và ngôn ngữ hình thức**

## 1. Giới thiệu

Dự án xây dựng phần mềm hỗ trợ xử lý văn phạm chính quy và ôtômát hữu hạn. Hệ thống cung cấp các chức năng kiểm tra văn phạm, chuyển đổi giữa Grammar, NFA, DFA, mô phỏng chuỗi và phân tích ngôn ngữ thông qua giao diện trực quan.

## 2. Chức năng chính

- **Xử lý văn phạm:** Nhập, kiểm tra, phân loại và chuẩn hóa văn phạm.
- **Chuyển đổi:** Thực hiện chuyển đổi Grammar → NFA, NFA → DFA và FA → Grammar.
- **Mô phỏng:** Kiểm tra chuỗi, mô phỏng và truy vết trạng thái.
- **Phân tích ngôn ngữ:** Sinh chuỗi, kiểm tra tính rỗng, hữu hạn và tương đương giữa hai ôtômát.
- **Giao diện:** Hiển thị đồ thị, bảng chuyển trạng thái và kết quả xử lý.

## 3. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình chính |
| Tkinter | Xây dựng giao diện |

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
