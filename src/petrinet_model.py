import xml.etree.ElementTree as ET
from typing import Dict, Set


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
        self.initial_marking: Set[str] = set() # Tập các place có token ban đầu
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
