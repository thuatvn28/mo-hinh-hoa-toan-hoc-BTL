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

## 📘 Module: `petrinet_model.py`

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
Lớp hoạt động như một "thùng chứa" (container) cho toàn bộ mạng lưới.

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
Lý do thiết kế:
* `self.pre` và `self.post` đóng vai trò như bảng tra cứu tốc độ cao. Thuật toán BFS/BDD có thể lấy ngay lập tức danh sách các Place cần thiết để kích hoạt một Transition mà không cần duyệt lại toàn bộ danh sách cung, giúp giảm độ phức tạp thuật toán.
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

#### Xử lý Logic Cung (`add_arc`)
Hàm chuyển đổi danh sách cung tuyến tính thành logic vận hành của mạng khi đọc file.
```python
def add_arc(self, arc: Arc):
    self.arcs.append(arc) # Lưu vào danh sách thô (để in ấn/debug)

    # PHÂN LOẠI VÀ XÂY DỰNG LOGIC:
    
    # 1. Cung đi từ Place -> Transition (Điều kiện kích hoạt - Pre)
    if arc.source_id in self.places and arc.target_id in self.transitions:
        self.pre[arc.target_id].add(arc.source_id)

    # 2. Cung đi từ Transition -> Place (Hệ quả kích hoạt - Post)
    elif arc.source_id in self.transitions and arc.target_id in self.places:
        self.post[arc.source_id].add(arc.target_id)
```
* **Cơ chế hoạt động:** Thay vì để các thuật toán (BFS/BDD) phải tự đi tìm xem "cung này nối cái gì với cái gì" mỗi lần chạy, hàm này phân loại ngay lập tức:
    * `self.pre[t]`: Chứa tất cả các token cần phải thu hồi khi `Transition` khai hỏa.
    * `self.post[t]`: Chứa tất cả các token sẽ được sinh ra khi `Transition` khai hỏa.

#### Thiết lập Trạng thái Đầu (`set_initial_marking`)
Hàm thiết lập điểm xuất phát ($M_0$) cho toàn bộ quá trình phân tích.
```python
def set_initial_marking(self, place_id: str):
    # Kiểm tra an toàn: Chỉ thêm nếu Place thực sự tồn tại
    if place_id in self.places:
        self.initial_marking.add(place_id)
    else:
        print(f"Cảnh báo: Đánh dấu ban đầu cho Vị trí không tồn tại '{place_id}'")
```
* **Tính chất**: Sử dụng `Set` để lưu trữ đảm bảo tính duy nhất. Trong mạng 1-safe, dù file input có lỡ khai báo trùng lặp (<initialMarking> xuất hiện 2 lần cho cùng 1 chỗ), logic chương trình vẫn đúng (chỉ lưu 1 lần).

#### Kiểm tra Nhất quán (`verify_consistency`)
Hàm này đóng vai trò là chốt chặn an toàn (Sanity Check) cho **Task 1**. Nó duyệt qua toàn bộ danh sách cung đã lưu trữ để kiểm tra tính toàn vẹn của cấu trúc mạng.

```python
def verify_consistency(self):
    # Tạo một tập hợp chứa tất cả các ID hợp lệ (Places + Transitions)
    all_nodes = self.places.keys() | self.transitions.keys()

    errors_found = False
    for arc in self.arcs:
        # Kiểm tra nguồn cung
        if arc.source_id not in all_nodes:
            print(f"Lỗi: Nguồn '{arc.source_id}' không tồn tại.")
            errors_found = True
            
        # Kiểm tra đích cung
        if arc.target_id not in all_nodes:
            print(f"Lỗi: Đích '{arc.target_id}' không tồn tại.")
            errors_found = True
            
    return not errors_found
```
Mục đích:
* Đảm bảo rằng mọi cung đều kết nối với các Nút (Node) thực sự tồn tại trong mạng.
* Ngăn chặn các lỗi "dangling pointer" (con trỏ treo) hoặc lỗi runtime khi chạy thuật toán duyệt đồ thị sau này.

## 📗 Module: `parse_pnml.py`

Module này thực hiện **Task 1** của dự án. Nó hoạt động như một "thông dịch viên", chuyển đổi dữ liệu thô từ file XML (`.pnml`) thành các đối tượng Python (`PetriNet`) mà chương trình có thể hiểu và xử lý được.

### Các thành phần chính

#### Thư viện sử dụng
* `xml.etree.ElementTree`: Thư viện chuẩn của Python dùng để phân tích cú pháp XML. Được chọn vì tính đơn giản, hiệu quả và không yêu cầu cài đặt thêm (built-in).

#### Hàm chính: `parse_pnml(file_path)`

Quy trình xử lý dữ liệu diễn ra theo các bước tuần tự sau:

1.  **Khởi tạo:**
    * Tạo một đối tượng `PetriNet` rỗng để chứa dữ liệu.
    * Sử dụng `ET.parse(file_path)` để đọc file và tạo cây XML (ElementTree).

2.  **Duyệt cây XML (Parsing Loop):**
    Hàm sử dụng phương thức `.findall()` với XPath (`.//tag`) để tìm kiếm các thẻ cần thiết bất kể chúng nằm sâu bao nhiêu trong cấu trúc file.

    * **Bước 2a - Đọc Vị trí (Places):**
        * Tìm tất cả thẻ `<place>`.
        * Lấy thuộc tính `id`.
        * Kiểm tra thẻ con `<initialMarking>` để xác định trạng thái đầu (token).
        * Gọi `net.add_place()` và `net.set_initial_marking()`.

    * **Bước 2b - Đọc Chuyển tiếp (Transitions):**
        * Tìm tất cả thẻ `<transition>`.
        * Lấy thuộc tính `id`.
        * Gọi `net.add_transition()`. *Lưu ý: Bước này cũng tự động khởi tạo cấu trúc đồ thị `pre`/`post` rỗng.*

    * **Bước 2c - Đọc Cung (Arcs):**
        * Tìm tất cả thẻ `<arc>`.
        * Lấy các thuộc tính `id`, `source`, `target`.
        * Gọi `net.add_arc()`. *Lưu ý: Bước này kích hoạt logic "biên dịch" để điền dữ liệu vào cấu trúc `pre`/`post`.*

3.  **Kiểm tra Nhất quán (Validation):**
    * Sau khi đọc xong, gọi `net.verify_consistency()` để đảm bảo dữ liệu toàn vẹn.
    * Nếu phát hiện lỗi (ví dụ: cung trỏ đến ID không tồn tại), hàm sẽ trả về `None` để ngăn chương trình chạy tiếp với dữ liệu sai.

4.  **Xử lý Lỗi (Error Handling):**
    * `ET.ParseError`: Bắt lỗi nếu file XML bị hỏng (cú pháp sai).
    * `FileNotFoundError`: Bắt lỗi nếu đường dẫn file không đúng.