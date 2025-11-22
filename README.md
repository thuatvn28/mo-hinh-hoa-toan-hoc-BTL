# Tạo và kích hoạt môi trường ảo venv
```bash
python -m venv .venv
```
Window: 
```bash
.venv\Scripts\activate
```
macOS / Linux: 
```bash
source .venv/bin/activate
```
# Cài đặt các thư viện cần thiết
```bash
pip install -r requirements.txt
```
# Hướng dẫn chạy chương trình
1.  **Chuẩn bị:**
    Tải và mở thư mục gốc của dự án
2.  **Chạy chương trình chính:**
    Sử dụng lệnh sau để thực thi chương trình:

    ```bash
    python src/main.py
    ```
3.  **Kết quả:**
    Chương trình sẽ thực hiện lần lượt:
    * Phân tích (Parse) file PNML và kiểm tra tính nhất quán.
    * Tìm không gian trạng thái bằng thuật toán BFS (Task 2).
    * Tìm không gian trạng thái bằng thuật toán BDD (Task 3).
    * So sánh kết quả (số lượng trạng thái) và thời gian chạy giữa hai phương pháp.