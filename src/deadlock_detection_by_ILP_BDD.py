from pyeda.boolalg.bdd import bddvar, BDDONE, BDDZERO
import pulp
from find_reachable_byBDD import find_reachable_byBDD

def Deadlock_detection(pn):
    # Lấy bdd chứa tất cả trạng thái reachable
    reachable_bdd = find_reachable_byBDD(pn)

    # Tạo ILP model
    ilp_model = pulp.LpProblem("Deadlock_Detection", pulp.LpMaximize)
    m = {p : pulp.LpVariable(f"m_{p}", cat="Binary") for p in pn.places}
    ilp_model += 0

    # Ràng buộc: Trạng thái deadlock (không có transition nào enabled)
    for t in pn.transitions.keys():
        y_t = pulp.LpVariable('y_' + t, cat='Binary')
        for p in pn.pre[t]:
            ilp_model += m[p] <= 0 + (1 - y_t) * 1000
        ilp_model += y_t == 1


    # giải ILP
    solver = pulp.PULP_CBC_CMD(msg=0)
    status = ilp_model.solve(solver)

    if status == pulp.LpStatusOptimal:
        deadlock_marking = {p: int(m[p].varValue) for p in pn.places}
        #  Kiểm tra deadlock_marking có trong reachable_bdd không
        is_reachable = True
        for p_id, token in deadlock_marking.items():
            if token:
                if not (reachable_bdd & bddvar(p_id).is_one()):
                    is_reachable = False
                    break
        if is_reachable:
            return deadlock_marking
    return None
        