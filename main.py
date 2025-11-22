import xml.etree.ElementTree as ET
from typing import Dict, Set
import time

# Task2
from collections import deque

# Task3
from pyeda.boolalg.bdd import bddvar, BDDONE, BDDZERO


def conjunctionHelper(bdd_list):
    res = BDDONE
    for t in bdd_list:
        res = res & t
    return res


def disjunctionHelper(bdd_list):
    res = BDDZERO
    for t in bdd_list:
        res = res | t
    return res


# def conjunctionHelper(bdd_list):
#     if not bdd_list:
#         return BDDONE
#     if len(bdd_list) == 1:
#         return bdd_list[0]
#     mid = len(bdd_list) // 2
#     left = conjunctionHelper(bdd_list[:mid])
#     right = conjunctionHelper(bdd_list[mid:])
#     return left & right


# def disjunctionHelper(bdd_list):
#     if not bdd_list:
#         return BDDZERO
#     if len(bdd_list) == 1:
#         return bdd_list[0]
#     mid = len(bdd_list) // 2
#     left = disjunctionHelper(bdd_list[:mid])
#     right = disjunctionHelper(bdd_list[mid:])
#     return left | right


class Place:

    def __init__(self, id: str):
        self.id = id

    def __repr__(self):
        return "Place(id='" + self.id + "')"


class Transition:

    def __init__(self, id: str):
        self.id = id

    def __repr__(self):
        return f"Transition(id='{self.id}')"


class Arc:

    def __init__(self, id: str, source_id: str, target_id: str):
        self.id = id
        self.source_id = source_id
        self.target_id = target_id

    def __repr__(self):
        return f"Arc(id='{self.id}', '{self.source_id}'->'{self.target_id}')"


class PetriNet:

    def __init__(self):
        self.places: Dict[str, Place] = {}
        self.transitions: Dict[str, Transition] = {}
        self.initial_marking: Set[str] = set()
        self.arcs: list[Arc] = []

        self.pre: Dict[str, Set[str]] = {}
        self.post: Dict[str, Set[str]] = {}

    def add_place(self, place: Place):
        self.places[place.id] = place

    def add_transition(self, trans: Transition):
        self.transitions[trans.id] = trans

        self.pre[trans.id] = set()
        self.post[trans.id] = set()

    def add_arc(self, arc: Arc):
        self.arcs.append(arc)
        if arc.source_id in self.places and arc.target_id in self.transitions:
            trans_id = arc.target_id
            place_id = arc.source_id
            self.pre[trans_id].add(place_id)

        elif arc.source_id in self.transitions and arc.target_id in self.places:
            trans_id = arc.source_id
            place_id = arc.target_id
            self.post[trans_id].add(place_id)

    def set_initial_marking(self, place_id: str):
        if place_id in self.places:
            self.initial_marking.add(place_id)
        else:
            print(f"Cảnh báo: Đánh dấu ban đầu cho Vị trí không tồn tại '{place_id}'")

    def verify_consistency(self):

        all_nodes = (
            self.places.keys() | self.transitions.keys()
        )  # Hợp 2 tập hợp ID (gồm các places và transitions) thành một kho nodes

        errors_found = False
        for arc in self.arcs:
            if (
                arc.source_id not in all_nodes
            ):  # Nếu không tồn tại nguồn trong kho nodes
                print(
                    f"Lỗi nhất quán! Cung '{arc.id}' có nguồn không tồn tại: '{arc.source_id}'"
                )
                errors_found = True
            if arc.target_id not in all_nodes:  # Nếu không tồn tại đích trong kho nodes
                print(
                    f"Lỗi nhất quán! Cung '{arc.id}' có đích không tồn tại: '{arc.target_id}'"
                )
                errors_found = True
        return not errors_found

    def __str__(self):
        print(
            f"=== MẠNG PETRI ===\n"
            f"(Places): {list(self.places.keys())}\n"
            f"(Transitions): {list(self.transitions.keys())}\n"
            f"(Initial Marking): {self.initial_marking}\n"
            f"(Arcs): {len(self.arcs)}\n"
            f"=================="
        )
        return "--"


def parse_pnml(file_path: str) -> PetriNet | None:
    """
    Phân tích một file PNML và trả về một đối tượng PetriNet.
    """
    print(f"Đang phân tích file: {file_path} ...")
    net = PetriNet()

    try:
        tree = ET.parse(file_path)
        root = tree.getroot()

        # Dùng .// để tìm TẤT CẢ các thẻ con, bất kể chúng lồng sâu bao nhiêu
        # Cảnh báo: Cách này không xử lý XML namespace.
        # Nếu file PNML phức tạp hơn, sẽ cần xử lý namespace.

        # Nút
        for place_tag in root.findall(".//place"):
            place_id = place_tag.get("id")
            if place_id:
                net.add_place(Place(place_id))

                if place_tag.find("initialMarking") is not None:
                    net.set_initial_marking(place_id)

        for trans_tag in root.findall(".//transition"):
            trans_id = trans_tag.get("id")
            if trans_id:
                net.add_transition(Transition(trans_id))

        # Cung
        for arc_tag in root.findall(".//arc"):
            arc_id = arc_tag.get("id")
            source_id = arc_tag.get("source")
            target_id = arc_tag.get("target")
            if arc_id and source_id and target_id:
                net.add_arc(Arc(arc_id, source_id, target_id))

        # Xác minh tính nhất quán
        if not net.verify_consistency():
            return None

        print("Phân tích thành công!")
        return net

    except ET.ParseError as e:
        print(f"Lỗi phân tích XML: {e}")
        return None
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file '{file_path}'")
        return None


def find_reachable_byBFS(net: PetriNet):
    print("------Start BFS!-------")
    start_time = time.time()
    q = deque()
    visited: Set[frozenset] = set()
    initial_state = frozenset(net.initial_marking)
    q.append(initial_state)
    visited.add(initial_state)
    while q:
        current_marking = q.popleft()
        for trans_id in net.transitions.keys():
            input_places = net.pre[trans_id]
            if input_places.issubset(current_marking):
                output_places = net.post[trans_id]
                new_state = frozenset(current_marking - input_places | output_places)
                if new_state not in visited:
                    q.append(new_state)
                    visited.add(new_state)
    end_time = time.time()
    print(f"Thời gian chạy BFS: {(end_time - start_time):.15f}")
    # for m in sorted(visited, key=lambda s: sorted(s)):
    #     print(set(m))

    return visited


def find_reachable_byBDD(net: PetriNet):
    print("\n------Start BDD!-------")
    start_time = time.time()

    # 1. TẠO BIẾN BDD (Cần 2 bộ: v (hiện tại) và v_prime (tiếp theo))
    # Đây là khái niệm mới và là mấu chốt.
    # v đại diện cho trạng thái hiện tại (current_marking)
    # v_prime đại diện cho trạng thái tiếp theo (new_marking)

    v = {}  # Dict lưu các biến BDD cho trạng thái hiện tại
    v_prime = {}  # Dict lưu các biến BDD cho trạng thái tiếp theo

    # Lấy danh sách ID các place, sắp xếp để đảm bảo thứ tự
    place_ids = sorted(list(net.places.keys()))

    for place_id in place_ids:
        v[place_id] = bddvar(place_id)
        v_prime[place_id] = bddvar(place_id + "_prime")

    # 2. TẠO BDD CHO TRẠNG THÁI BAN ĐẦU (Dùng biến 'v')
    initial_bdd_terms = []
    for place_id in place_ids:
        if place_id in net.initial_marking:
            initial_bdd_terms.append(v[place_id])
        else:
            initial_bdd_terms.append(~v[place_id])
    initial_state = conjunctionHelper(initial_bdd_terms)  # BDD

    # 3. TẠO QUAN HỆ CHUYỂN TIẾP (Transition Relation - TR)
    # Đây là BDD mô tả TẤT CẢ các luật chơi
    # TR = (luật của t1) OR (luật của t2) OR (luật của t3) ...

    tr_list = []  # Sẽ chứa các BDD cho luật của mỗi transition

    for trans_id in net.transitions.keys():
        pre = net.pre[trans_id]
        post = net.post[trans_id]

        # Xây dựng luật cho transition 'trans_id'
        # Luật = (Pre-condition) AND (Post-condition) AND (Frame)

        # Pre-condition: AND of v[p] for p in pre (BDD)
        pre_cond = conjunctionHelper([v[p] for p in pre]) if pre else BDDONE
        # Post-condition: AND of v_prime[p] for p in post (BDD)
        post_cond = conjunctionHelper([v_prime[p] for p in post]) if post else BDDONE

        # c. Frame (Phần không đổi):
        # - Các place bị tiêu thụ (pre - post) sẽ là 0 (ở v_prime)
        # - Các place không liên quan (not in pre | post) sẽ giữ nguyên giá trị

        frame_cond_parts = []
        consumed = pre - post
        unchanged = set(place_ids) - (pre | post)

        for p in consumed:
            frame_cond_parts.append(~v_prime[p])  # Phải là 0 ở trạng thái mới

        for p in unchanged:
            # v[p] == v_prime[p] (giữ nguyên giá trị)
            frame_cond_parts.append(~(v[p] ^ (v_prime[p])))

        frame_cond = conjunctionHelper(frame_cond_parts) if frame_cond_parts else BDDONE

        # Gộp lại
        tr_t = pre_cond & post_cond & frame_cond
        tr_list.append(tr_t)

    # TR là một BDD khổng lồ, đại diện cho TẤT CẢ các bước đi
    TR = disjunctionHelper(tr_list) if tr_list else BDDZERO

    # 4. VÒNG LẶP FIXPOINT (Vết dầu loang)

    Reachable = initial_state  # Vết loang ban đầu

    # Tạo map để đổi tên v_prime -> v
    v_vars_list = list(v.values())
    v_prime_to_v_map = {v_prime[p]: v[p] for p in place_ids}

    i = 0
    while True:
        i += 1
        OldReachable = Reachable

        # Đây là phép "tính toán ảnh" (SymbolicFire)
        # 1. Lấy trạng thái hiện tại (OldReachable) VÀ Luật chơi (TR)
        # 2. Loại bỏ các biến 'v' (exist)
        # -> Kết quả là các trạng thái mới, nhưng dùng biến 'v_prime'
        New_v_prime = (OldReachable & TR).smoothing(v_vars_list)
        # 3. Đổi tên các biến 'v_prime' thành 'v'
        New_v = New_v_prime.compose(v_prime_to_v_map)

        # 4. Gộp vết loang mới vào vết loang cũ (phép OR)
        Reachable = OldReachable | New_v

        # 5. Kiểm tra hội tụ (khi không còn gì mới)
        if Reachable == OldReachable:
            break

    # print(f"Fixpoint hội tụ sau {i} bước.")

    # 5. ĐẾM KẾT QUẢ
    # Yêu cầu thư viện BDD đếm xem BDD 'Reachable' đại diện cho bao nhiêu trạng thái

    end_time = time.time()
    print(f"BDD Hoàn tất. Thời gian: {end_time - start_time:.15f} giây.")
    return Reachable


# ======================================================================
# CHẠY THỬ
# ======================================================================

if __name__ == "__main__":
    file_name = "file.pnml"

    # 1. Chạy bộ phân tích
    my_petri_net = parse_pnml(file_name)
    if my_petri_net:
        print("\n--- Kết quả Nhiệm Vụ 1 ---")
        print(my_petri_net)

        # --- Chạy Nhiệm Vụ 2 ---
        bfs_states = find_reachable_byBFS(my_petri_net)

        # --- Chạy Nhiệm Vụ 3 ---
        bdd_reachable_states = find_reachable_byBDD(my_petri_net)

        print(f"Phương pháp BFS Tường minh (Task 2):")
        print(f"  > Tổng số trạng thái tìm được: {len(bfs_states)}")

        print(f"\nPhương pháp BDD Tượng trưng (Task 3):")
        print(
            f"  > Tổng số trạng thái tìm được: {bdd_reachable_states.satisfy_count()}"
        )
        print("HELO")
        if len(bfs_states) == bdd_reachable_states.satisfy_count():
            print("\nOK: Cả hai phương pháp tìm ra cùng một số lượng trạng thái!")
        else:
            print("\nLỖI: Hai phương pháp ra kết quả khác nhau!")
