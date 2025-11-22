import time
from collections import deque
from petrinet_model import PetriNet
from typing import Set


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
