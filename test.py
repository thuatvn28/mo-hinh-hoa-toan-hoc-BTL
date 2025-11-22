import xml.etree.ElementTree as ET
from typing import Dict, Set
import time

# Task2
from collections import deque

# Task3
# --- PyEDA BDD ---
# from pyeda.inter import bddvar, And, Or, expr2bdd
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

        all_nodes = self.places.keys() | self.transitions.keys()  # Hợp 2 tập hợp ID

        errors_found = False
        for arc in self.arcs:
            if arc.source_id not in all_nodes:
                print(
                    f"Lỗi nhất quán! Cung '{arc.id}' có nguồn không tồn tại: '{arc.source_id}'"
                )
                errors_found = True
            if arc.target_id not in all_nodes:
                print(
                    f"Lỗi nhất quán! Cung '{arc.id}' có đích không tồn tại: '{arc.target_id}'"
                )
                errors_found = True
        return not errors_found

    def __str__(self):
        return (
            f"=== MẠNG PETRI ===\n"
            f"Vị trí (Places): {list(self.places.keys())}\n"
            f"Chuyển tiếp (Transitions): {list(self.transitions.keys())}\n"
            f"Trạng thái ban đầu (Initial Marking): {self.initial_marking}\n"
            f"Số lượng Cung (Arcs): {len(self.arcs)}\n"
            f"=================="
        )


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
    print(f"Trạng thái ban đầu: {set(initial_state)}")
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


# Thay thế: hàm find_reachable_byBDD (toàn bộ) -------------------------
def _exist_eliminate(f, v_vars_list):
    """
    Thực hiện existential elimination trên BDD 'f' với danh sách biến v_vars_list.
    Thử nhiều API khác nhau để tương thích với nhiều phiên bản PyEDA.
    Trả về BDD chứa các biến còn lại (thường là v_prime).
    """
    # 1) nếu đối tượng có method 'exist'
    if hasattr(f, "exist"):
        try:
            return f.exist(v_vars_list)
        except Exception:
            pass

    # 2) thử module-level exist nếu tồn tại
    try:
        from pyeda.boolalg import bdd as _bdd_mod

        if hasattr(_bdd_mod, "exist"):
            try:
                return _bdd_mod.exist(f, v_vars_list)
            except Exception:
                pass
    except Exception:
        pass

    # 3) thử smoothing (một số version hỗ trợ)
    if hasattr(f, "smoothing"):
        try:
            return f.smoothing(v_vars_list)
        except Exception:
            pass

    # 4) thử loại bỏ từng biến bằng restrict(var->0) | restrict(var->1)
    if hasattr(f, "restrict"):
        try:
            g = f
            for var in v_vars_list:
                g0 = g.restrict({var: 0})
                g1 = g.restrict({var: 1})
                g = g0 | g1
            return g
        except Exception:
            pass

    # 5) Fallback: enumerate satisfying assignments và dựng BDD mới (chậm)
    # Dùng khi mọi API symbolic không khả dụng.
    print(
        "WARNING: existential elimination fallback to explicit enumeration (may be slow)."
    )
    try:
        sat_iter = f.satisfy_all()  # generator of dict {var: 0/1 or True/False}
    except Exception:
        # không có satisfy_all -> không thể làm tiếp
        raise RuntimeError(
            "Cannot perform existential elimination: no supported API and no satisfy_all fallback."
        )

    from pyeda.boolalg.bdd import BDDZERO, BDDONE

    New_v_prime = BDDZERO
    for pt in sat_iter:
        # pt: mapping var_obj -> True/False or 1/0
        # build term on v_prime variables (keep only keys that are in v_vars_list complement is assumed)
        term = BDDONE
        for var, val in pt.items():
            bit = 1 if bool(val) else 0
            term = term & (var if bit else ~var)
        New_v_prime = New_v_prime | term

    return New_v_prime


def find_reachable_byBDD(net: PetriNet):
    """
    Phiên bản robust của BDD-based reachability.
    Thay thế toàn bộ hàm cũ.
    """
    print("\n--- Bắt đầu Nhiệm vụ 3: BDD Tượng trưng ---")
    start_time = time.time()

    # 1. tạo biến BDD
    v = {}
    v_prime = {}
    place_ids = sorted(list(net.places.keys()))
    for place_id in place_ids:
        v[place_id] = bddvar(place_id)
        v_prime[place_id] = bddvar(place_id + "_prime")

    # 2. initial state (BDD)
    initial_terms = []
    for place_id in place_ids:
        if place_id in net.initial_marking:
            initial_terms.append(v[place_id])
        else:
            initial_terms.append(~v[place_id])
    initial_state = conjunctionHelper(initial_terms)

    # 3. build transition relation TR (BDD)
    tr_list = []
    for trans_id in net.transitions.keys():
        pre = net.pre[trans_id]
        post = net.post[trans_id]

        pre_cond = conjunctionHelper([v[p] for p in pre]) if pre else BDDONE
        post_cond = conjunctionHelper([v_prime[p] for p in post]) if post else BDDONE

        frame_parts = []
        consumed = pre - post
        unchanged = set(place_ids) - (pre | post)

        for p in consumed:
            frame_parts.append(~v_prime[p])
        for p in unchanged:
            frame_parts.append(~(v[p] ^ v_prime[p]))

        frame_cond = conjunctionHelper(frame_parts) if frame_parts else BDDONE
        tr_list.append(pre_cond & post_cond & frame_cond)

    TR = disjunctionHelper(tr_list) if tr_list else BDDZERO

    # 4. fixpoint loop
    Reachable = initial_state
    v_vars_list = list(v.values())
    v_prime_to_v_map = {v_prime[p]: v[p] for p in place_ids}

    print("Bắt đầu vòng lặp Fixpoint...")
    i = 0
    while True:
        i += 1
        OldReachable = Reachable

        # existential elimination: loại bỏ các biến 'v', chỉ còn v_prime
        f = OldReachable & TR
        New_v_prime = _exist_eliminate(f, v_vars_list)

        # đổi tên v_prime -> v
        New_v = New_v_prime.compose(v_prime_to_v_map)

        # gộp
        Reachable = OldReachable | New_v

        # hội tụ
        if Reachable == OldReachable:
            break

    print(f"Fixpoint hội tụ sau {i} bước.")

    # 5. ĐẾM KẾT QUẢ (robust: thử satisfy_count, ngược lại fallback enumerate)
    num_states = None

    # 1) nếu BDD có satisfy_count, thử gọi (khả năng nhận args khác nhau giữa phiên bản)
    if hasattr(Reachable, "satisfy_count"):
        try:
            # một số phiên bản accept list vars, một số thì không
            num_states = Reachable.satisfy_count(v_vars_list)
        except TypeError:
            # try no-arg
            num_states = Reachable.satisfy_count()

    # 2) nếu không có, thử sat_count (cũ)
    if num_states is None and hasattr(Reachable, "sat_count"):
        try:
            num_states = Reachable.sat_count(v_vars_list)
        except Exception:
            try:
                num_states = Reachable.sat_count()
            except Exception:
                num_states = None

    # 3) fallback: enumerate satisfy_all() và đếm các assignment trên v_vars_list
    if num_states is None:
        print(
            "WARNING: falling back to enumeration (satisfy_all) to count states — may be slow."
        )
        seen = set()
        # Reachable.satisfy_all() yields dicts mapping var_obj -> True/False (or 1/0)
        for sol in Reachable.satisfy_all():
            key = tuple(1 if bool(sol.get(var, 0)) else 0 for var in v_vars_list)
            seen.add(key)
        num_states = len(seen)

    # now num_states is an int
    end_time = time.time()
    print(f"BDD Hoàn tất. Thời gian: {end_time - start_time:.6f} giây.")
    return num_states


# ---------------------------------------------------------------------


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
        bdd_num_states = find_reachable_byBDD(my_petri_net)

        print("\n" + "=" * 30)
        print("  TỔNG KẾT SO SÁNH (TASK 2 vs TASK 3)")
        print("=" * 30)
        print(f"Phương pháp BFS Tường minh (Task 2):")
        print(f"  > Tổng số trạng thái tìm được: {len(bfs_states)}")

        print(f"\nPhương pháp BDD Tượng trưng (Task 3):")
        print(f"  > Tổng số trạng thái tìm được: {bdd_num_states}")

        if len(bfs_states) == bdd_num_states:
            print("\nOK: Cả hai phương pháp tìm ra cùng một số lượng trạng thái!")
        else:
            print("\nLỖI: Hai phương pháp ra kết quả khác nhau!")
