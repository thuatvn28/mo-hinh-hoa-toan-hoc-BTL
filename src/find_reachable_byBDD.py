# Task3
from pyeda.boolalg.bdd import bddvar, BDDONE, BDDZERO
import time
from petrinet_model import PetriNet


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
        # pre_only:  Các vị trí chỉ bị tiêu thụ (Token mất đi: 1 -> 0)
        pre_only = pre - post

        # post_only: Các vị trí chỉ được sinh ra (Token thêm vào: 0 -> 1)
        post_only = post - pre

        # loop:      Các vị trí vòng lặp (Vừa vào vừa ra: 1 -> 1).
        # Token bị lấy đi rồi trả lại ngay lập tức -> Coi như không đổi.
        loop = pre & post

        # unchanged: Các vị trí không liên quan đến transition này -> Giữ nguyên giá trị.
        unchanged = set(place_ids) - (pre | post)

        # ĐIỀU KIỆN KÍCH HOẠT (PRE-CONDITION)
        pre_terms = [v[p] for p in pre] + [~v[p] for p in post_only]
        pre_cond = conjunctionHelper(pre_terms) if pre_terms else BDDONE

        # TRẠNG THÁI KẾ TIẾP (POST-CONDITION)
        post_terms = [v_prime[p] for p in post] + [~v_prime[p] for p in pre_only]
        post_cond = conjunctionHelper(post_terms) if post_terms else BDDONE

        # KHUNG CỐ ĐỊNH (FRAME CONDITION)
        frame_terms = [~(v[p] ^ v_prime[p]) for p in unchanged | loop]
        frame_cond = conjunctionHelper(frame_terms) if frame_terms else BDDONE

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
