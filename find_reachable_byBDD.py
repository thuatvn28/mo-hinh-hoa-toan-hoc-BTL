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
