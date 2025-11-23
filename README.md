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
# 📂 Cấu trúc Dự án

Mã nguồn được chia thành các module biệt lập để dễ quản lý và bảo trì:

* `main.py`: Điểm khởi chạy của chương trình. Điều phối việc đọc file, gọi các thuật toán và so sánh kết quả.
* `petrinet_model.py`: Định nghĩa các lớp dữ liệu (`Place`, `Transition`, `Arc`, `PetriNet`) và chứa logic kiểm tra tính nhất quán (`verify_consistency`).
* `parse_pnml.py`: Chứa hàm xử lý đọc file XML (`.pnml`) và chuyển đổi thành đối tượng `PetriNet`.
* `find_reachable_byBFS.py`: Cài đặt thuật toán tìm kiếm theo chiều rộng (BFS) để tính toán không gian trạng thái một cách tường minh (Task 2).
* `find_reachable_byBDD.py`: Cài đặt thuật toán tính toán tượng trưng sử dụng Binary Decision Diagrams (BDD) với thư viện `pyeda` (Task 3).
* `file.pnml`: File dữ liệu đầu vào mẫu (Mạng Petri).

# ✨ Các tính năng đã thực hiện

* **Task 1: PNML Parsing**
    * Đọc file chuẩn PNML.
    * Xây dựng biểu diễn nội bộ (Internal Representation).
    * Kiểm tra tính nhất quán (Consistency Check) của mạng.
* **Task 2: Explicit Reachability (BFS)**
    * Duyệt đồ thị trạng thái bằng hàng đợi (Queue).
    * Lưu trữ trạng thái bằng `frozenset`.
* **Task 3: Symbolic Reachability (BDD)**
    * Mã hóa trạng thái và chuyển tiếp bằng biến Boolean.
    * Sử dụng thư viện `pyeda` để tính toán điểm bất động (Fixed-point iteration).
    * Tối ưu hóa tính toán trên không gian trạng thái lớn.

## 📘 Chi tiết Module: `petrinet_model.py`

Module này đóng vai trò là **xương sống (backbone)** của toàn bộ dự án. Nó định nghĩa các cấu trúc dữ liệu cốt lõi để biểu diễn một mạng Petri trong bộ nhớ máy tính.

Thay vì chỉ lưu trữ dữ liệu thô, module này được thiết kế tối ưu để hỗ trợ các thuật toán tìm kiếm (BFS, BDD) chạy hiệu quả nhất.

### 1. Các Lớp Cơ Bản (Basic Classes)
Đây là các thành phần nhỏ nhất cấu thành nên mạng:

* **`class Place`**: Đại diện cho một Vị trí.
    * Chứa `id` (định danh duy nhất).
    * Phương thức `__repr__` được ghi đè để hiển thị khi debug (ví dụ: `Place(id='p1')`).
* **`class Transition`**: Đại diện cho một Chuyển tiếp.
* **`class Arc`**: Đại diện cho một Cung nối, chứa thông tin `source_id` (nguồn) và `target_id` (đích).

### 2. Lớp Chính: `class PetriNet`
Đây là lớp hoạt động như một "thùng chứa" (container) cho toàn bộ mạng lưới.

#### Cấu trúc dữ liệu (`__init__`)
Module duy trì hai hệ thống lưu trữ song song để tối ưu hóa hiệu năng truy xuất:

```python
# Tra cứu nhanh Place theo ID
self.places: Dict[str, Place] = {}   

# Tra cứu nhanh Transition theo ID
self.transitions: Dict[str, Transition] = {}

# Danh sách tuần tự (dùng cho in ấn/kiểm tra), không cần tra cứu bằng ID
self.arcs: list[Arc] = []               

# Tập hợp các Place có token ban đầu
self.initial_marking: Set[str] = set()   

# CẤU TRÚC TỐI ƯU CHO DUYỆT ĐỒ THỊ (O(1)):
self.pre: Dict[str, Set[str]] = {}       # Tập hợp đầu vào của mỗi Transition
self.post: Dict[str, Set[str]] = {}      # Tập hợp đầu ra của mỗi Transition
```
Lý do thiết kế: `self.pre` và `self.post` đóng vai trò như bảng tra cứu tốc độ cao. Thuật toán BFS/BDD có thể lấy ngay lập tức danh sách các Place cần thiết để kích hoạt một Transition mà không cần duyệt lại toàn bộ danh sách cung, giúp giảm độ phức tạp thuật toán.

##### Quyết định thiết kế (Design Decisions):
* Sử dụng *Dictionary (Hash Map)* cho `places` và `transitions` để tối ưu hóa việc truy xuất theo ID về độ phức tạp $O(1)$, giúp quá trình parsing file lớn không bị chậm.
* Sử dụng *Set (Hash Set)* cho `pre` và `post` conditions để tận dụng các phép toán tập hợp mạnh mẽ của Python (`issubset`, `union`, `difference`), yếu tố cốt lõi giúp thuật toán BFS và BDD đạt hiệu suất cao.

#### Quản lý Chuyển tiếp (`add_transition`)
Hàm này thực hiện nhiều việc hơn là chỉ lưu trữ dữ liệu. Nó đóng vai trò **khởi tạo cấu trúc đồ thị**.

```python
def add_transition(self, trans: Transition):
    self.transitions[trans.id] = trans
    # KHỞI TẠO CẤU TRÚC ĐỒ THỊ:
    # Tạo trước các tập hợp rỗng cho đầu vào (pre) và đầu ra (post)
    self.pre[trans.id] = set()
    self.post[trans.id] = set()
```

#### Xử lý Logic Cung (add_arc)
Hàm này thực hiện nhiều việc hơn là chỉ lưu trữ dữ liệu. Nó đóng vai trò **khởi tạo cấu trúc đồ thị**.

```python
def add_transition(self, trans: Transition):
    self.transitions[trans.id] = trans
    # KHỞI TẠO CẤU TRÚC ĐỒ THỊ:
    # Tạo trước các tập hợp rỗng cho đầu vào (pre) và đầu ra (post)
    self.pre[trans.id] = set()
    self.post[trans.id] = set()
```
