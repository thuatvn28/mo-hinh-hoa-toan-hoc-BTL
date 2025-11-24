## Tạo và kích hoạt môi trường ảo venv
Mở thư mục gốc (Thư mục có chứa thư mục src)
```bash
py -m venv .venv
```
Window: 
```bash
.venv\Scripts\activate
```
macOS / Linux: 
```bash
source .venv/bin/activate
```
## Cài đặt các thư viện cần thiết
```bash
pip install -r requirements.txt
```
## Hướng dẫn chạy chương trình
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

Module này thực hiện **Task 1** của dự án, chuyển đổi dữ liệu thô từ file XML (`.pnml`) thành các đối tượng Python (`PetriNet`) mà chương trình có thể hiểu và xử lý được.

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

## 📙 Module: `find_reachable_byBFS.py`

Module này thực hiện **Task 2** của dự án: Tính toán tường minh (Explicit) không gian trạng thái của mạng Petri bằng thuật toán **Breadth-First Search (BFS)**.

### Mục tiêu
Liệt kê toàn bộ các trạng thái (markings) có thể tới được từ trạng thái ban đầu bằng cách duyệt qua từng trạng thái một.

### Thiết kế Giải thuật

Thuật toán sử dụng mô hình "vết dầu loang" để khám phá không gian trạng thái.

#### 1. Khởi tạo
* Sử dụng `deque` (Double-ended Queue) từ thư viện `collections` để làm hàng đợi (queue) cho BFS. 
* Sử dụng `Set` để lưu trữ danh sách các trạng thái đã thăm (`visited`) tránh lặp vô hạn và giảm thời gian kiểm tra trùng lặp xuống $O(1)$.
* **Quan trọng:** Các trạng thái được lưu dưới dạng `frozenset`.
    * `set` trong Python là mutable (có thể thay đổi) nên không thể hash được và không thể thêm vào một `set` khác.
    * `frozenset` là immutable (bất biến), cho phép hash và lưu trữ an toàn trong tập `visited`.

#### 2. Vòng lặp BFS (BFS Loop)
Quá trình duyệt diễn ra như sau:

```python
while q:
    # 1. Lấy trạng thái đầu tiên ra khỏi hàng đợi
    current_marking = q.popleft()

    # 2. Duyệt qua TẤT CẢ các transition trong mạng
    for trans_id in net.transitions.keys():
        
        # 3. KIỂM TRA KÍCH HOẠT (Enabled Check)
        # Lấy tập hợp các Place đầu vào (Pre-set) của transition
        input_places = net.pre[trans_id]
        
        # Kiểm tra xem current_marking có chứa đủ các token đầu vào không
        # Sử dụng issubset() của Set (được tối ưu hóa cao trong CPython)
        if input_places.issubset(current_marking):
            
            # 4. KHAI HỎA (Fire) & TÍNH TRẠNG THÁI MỚI
            # Công thức: New = (Current - Pre) U Post
            output_places = net.post[trans_id]
            new_state = frozenset(current_marking - input_places | output_places)
            
            # 5. KIỂM TRA ĐÃ THĂM
            if new_state not in visited:
                q.append(new_state)
                visited.add(new_state)
```

## 📕 Module: `find_reachable_byBDD.py` 

Module này thực hiện **Task 3** của dự án: Tính toán tượng trưng (Symbolic) không gian trạng thái sử dụng **Binary Decision Diagrams (BDD)**.


### Thư viện sử dụng
* `pyeda` (Python Electronic Design Automation): Một thư viện mạnh mẽ để làm việc với đại số Boolean và BDD.

### Thiết kế Giải thuật

#### 1. Mã hóa Tượng trưng (Symbolic Encoding)
Thay vì lưu trữ từng trạng thái riêng lẻ, chúng ta mã hóa toàn bộ tập hợp trạng thái bằng các hàm Boolean.
* **Biến trạng thái:** Với mỗi Place $p_i$, ta tạo ra 2 biến BDD:
    * $v_i$: Đại diện cho trạng thái hiện tại (Current State).
    * $v'_i$ (v_prime): Đại diện cho trạng thái tiếp theo (Next State).
* **Trạng thái đầu:** Được mã hóa thành một biểu thức logic `initial_state` (ví dụ: $v_1 \land \neg v_2 \land v_3 \dots$).

#### 2. Xây dựng Quan hệ Chuyển tiếp (Transition Relation - TR)
TR là một BDD khổng lồ mô tả "luật chơi" của toàn bộ mạng.
$$TR = \bigvee_{t \in T} (Pre_t \land Post_t \land Frame_t)$$

Trong đó, với mỗi transition $t$:
* **Pre-condition ($Pre_t$):** Điều kiện kích hoạt (các Place đầu vào phải có token).
* **Post-condition ($Post_t$):** Trạng thái sau khi kích hoạt (các Place đầu ra sẽ có token).
* **Frame Condition ($Frame_t$):** Quy định rằng các Place *không liên quan* đến transition $t$ phải giữ nguyên giá trị (không đổi) khi chuyển từ $v$ sang $v'$.

```python
for trans_id in net.transitions.keys():
        pre = net.pre[trans_id]
        post = net.post[trans_id]
        # pre_only:  Các vị trí chỉ bị tiêu thụ (Token mất đi: 1 -> 0)
        pre_only = pre - post

        # post_only: Các vị trí chỉ được sinh ra (Token thêm vào: 0 -> 1)
        post_only = post - pre

        # loop:      Các vị trí vòng lặp (Vừa vào vừa ra: 1 -> 1).
        #            Token bị lấy đi rồi trả lại ngay lập tức -> Coi như không đổi.
        loop = pre & post

        # unchanged: Các vị trí không liên quan đến transition này -> Giữ nguyên giá trị.
        unchanged = set(place_ids) - (pre | post)

        # ĐIỀU KIỆN KÍCH HOẠT (PRE-CONDITION)
        # Logic Ràng buộc Chặt (Strict 1-safe Check):
        # 1. [v[p] for p in pre]: Tất cả đầu vào PHẢI CÓ token (v = 1).
        # 2. [~v[p] for p in post_only]: Tất cả đầu ra (nơi sắp nhận token) PHẢI ĐANG TRỐNG (v = 0).
        #    -> Điều này ngăn chặn việc đẩy thêm token vào nơi đã có (vi phạm 1-safe).
        pre_terms = [v[p] for p in pre] + [~v[p] for p in post_only]
        pre_cond = conjunctionHelper(pre_terms) if pre_terms else BDDONE

        # TRẠNG THÁI KẾ TIẾP (POST-CONDITION)
        # Logic Cập nhật Trạng thái (State Update):
        # 1. [v_prime[p] for p in post]: Đầu ra sẽ NHẬN được token (v' = 1).
        # 2. [~v_prime[p] for p in pre_only]: Đầu vào (chỉ bị tiêu thụ) sẽ MẤT token (v' = 0).
        post_terms = [v_prime[p] for p in post] + [~v_prime[p] for p in pre_only]
        post_cond = conjunctionHelper(post_terms) if post_terms else BDDONE

        # KHUNG CỐ ĐỊNH (FRAME CONDITION)
        # Logic Giữ Nguyên (Conservation):
        # Áp dụng cho cả 'unchanged' (không liên quan) và 'loop' (vòng lặp).
        # Phép toán: ~(v ^ v') tương đương với XNOR (v == v').
        # Nghĩa là: Trạng thái trước và sau phải GIỐNG HỆT NHAU.
        frame_terms = [~(v[p] ^ v_prime[p]) for p in unchanged | loop]
        frame_cond = conjunctionHelper(frame_terms) if frame_terms else BDDONE

        # Gộp lại
        tr_t = pre_cond & post_cond & frame_cond
        tr_list.append(tr_t)

    # TR là một BDD khổng lồ, đại diện cho TẤT CẢ các bước đi
    TR = disjunctionHelper(tr_list) if tr_list else BDDZERO

```
#### 3. Vòng lặp Điểm bất động (Fixed-Point Iteration)
Thay vì duyệt từng bước, thuật toán tính toán toàn bộ tập hợp trạng thái mới trong một bước duy nhất (Symbolic Image Computation).

```python
Reachable = initial_state # Bắt đầu với tập trạng thái đầu
# Tạo map để đổi tên v_prime -> v
v_vars_list = list(v.values()) 
# Mục đích: Chuẩn bị danh sách các biến 'v' (biến trạng thái hiện tại) 
# để truyền vào hàm .smoothing().
# Hàm smoothing cần biết chính xác các biến nào cần được "loại bỏ" (quantify out).

v_prime_to_v_map = {v_prime[p]: v[p] for p in place_ids}
# Mục đích: Tạo bản đồ (map) cho hàm .compose() (Đổi tên).
# Cấu trúc: { biến_cần_thay_thế (v') : biến_thay_vào (v) }
# Ví dụ: {'p1_prime': 'p1'}. Bản đồ này đảm bảo kết quả New_v_prime (ở dạng v')
# được chuyển đổi về định dạng v để có thể gộp vào tập Reachable.

i = 0
while True:
    i += 1
    # B1: Lưu lại trạng thái của "vết dầu" trước khi loang để so sánh sau này
    OldReachable = Reachable
    
    # B2: TÍNH TOÁN ẢNH (SYMBOLIC IMAGE COMPUTATION)
    # -----------------------------------------------------------------------
    # a. (OldReachable & TR):
    #    - Lấy tập trạng thái đang đứng (OldReachable).
    #    - Giao với "Luật chơi" (TR - Transition Relation).
    #    - Kết quả: Tạo ra các cặp chuyển đổi hợp lệ (Trạng thái cũ v -> Trạng thái mới v').
    #
    # b. .smoothing(v_vars_list):
    #    - Hành động: Xóa bỏ các biến hiện tại (v), chỉ giữ lại biến tương lai (v').
    #    - Ý nghĩa: "Quên đi nơi xuất phát, chỉ giữ lại đích đến".
    New_v_prime = (OldReachable & TR).smoothing(v_vars_list)
    
    # B3: ĐỔI TÊN BIẾN (RENAMING)
    # - New_v_prime đang được mô tả bằng biến tương lai v' (ví dụ: p1_prime).
    # - Để gộp vào Reachable, nó cần được mô tả bằng biến hiện tại v (ví dụ: p1).
    # - Hàm .compose() dùng bản đồ (map) để thay thế toàn bộ v' thành v.
    # - Ý nghĩa: Biến "tương lai" giờ trở thành "hiện tại" để làm bàn đạp cho vòng lặp sau.
    New_v = New_v_prime.compose(v_prime_to_v_map)

    # B4: HỢP NHẤT (UNION)
    # - Gộp những trạng thái mới tìm thấy (New_v) vào tập trạng thái đã biết.
    # - Phép '|' trong BDD tương đương với phép Hợp (Union) của tập hợp.
    Reachable = OldReachable | New_v

    # B5: KIỂM TRA HỘI TỤ (CONVERGENCE CHECK)
    # - Hỏi: "Sau khi cố gắng bước thêm 1 bước, tập trạng thái có to ra tí nào không?"
    # - Nếu Reachable vẫn y hệt OldReachable (không đổi), nghĩa là ta đã khám phá hết mọi ngóc ngách.
    # -> DỪNG VÒNG LẶP
    if Reachable == OldReachable:
        break
```
**Phân tích Hiệu năng**
* **Ưu điểm**: Có khả năng xử lý không gian trạng thái bùng nổ (State Space Explosion). Một node BDD có thể đại diện cho hàng ngàn trạng thái giống nhau.
* **Nhược điểm**: Chi phí khởi tạo (xây dựng TR) rất lớn. Với các mạng nhỏ và đơn giản (ít trạng thái), BDD thường chạy chậm hơn BFS do overhead của việc quản lý cấu trúc dữ liệu phức tạp.