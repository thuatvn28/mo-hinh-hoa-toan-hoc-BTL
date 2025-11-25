from parse_pnml import parse_pnml
from find_reachable_byBFS import find_reachable_byBFS
from find_reachable_byBDD import find_reachable_byBDD
from deadlock_detection_by_ILP_BDD import Deadlock_detection
import os

# ======================================================================
# CHẠY THỬ
# ======================================================================

if __name__ == "__main__":
    # file_name = "file.pnml"
    file_name = "test/petriNet_test1.pnml"

    # 1. Chạy bộ phân tích
    my_petri_net = parse_pnml(file_name)
    if my_petri_net:
        print(my_petri_net)

        # --- Chạy Nhiệm Vụ 2 ---
        bfs_states = find_reachable_byBFS(my_petri_net)

        # --- Chạy Nhiệm Vụ 3 ---
        print("\n------Start BDD!-------")
        bdd_reachable_states = find_reachable_byBDD(my_petri_net)

        print(f"\nPhương pháp BFS Tường minh (Task 2):")
        print(f"  > Tổng số trạng thái tìm được: {len(bfs_states)}")

        print(f"\nPhương pháp BDD Tượng trưng (Task 3):")
        print(
            f"  > Tổng số trạng thái tìm được: {bdd_reachable_states.satisfy_count()}"
        )
        if len(bfs_states) == bdd_reachable_states.satisfy_count():
            print("\nOK: Cả hai phương pháp tìm ra cùng một số lượng trạng thái!")
        else:
            print("\nLỖI: Hai phương pháp ra kết quả khác nhau!")

        # --- Chạy Nhiệm Vụ 4 ---
        print("\n------Start Deadlock Detection!-------")
        deadlock_marking = Deadlock_detection(my_petri_net)
        if deadlock_marking:
            print("\nPhát hiện trạng thái deadlock khả dĩ:")
            print(deadlock_marking)
        else:
            print("\nKhông tìm thấy trạng thái deadlock khả dĩ.")