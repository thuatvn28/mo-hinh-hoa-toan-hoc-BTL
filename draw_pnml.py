# import os

# os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin"
import xml.etree.ElementTree as ET
from graphviz import Digraph

# Thay 'model.pnml' bằng tên file PNML của bạn
PNML_FILE = "file.pnml"
OUTFILE = "petri_net"


def parse_pnml(fn):
    tree = ET.parse(fn)
    root = tree.getroot()
    # Tìm net → page (hỗ trợ trường hợp không có page)
    net = root.find(".//net")
    page = net.find("page") if net is not None else None

    container = page if page is not None else (net if net is not None else root)
    places = container.findall("place")
    transitions = container.findall("transition")
    arcs = container.findall("arc")
    return places, transitions, arcs


def draw_petri(places, transitions, arcs, outname="petri_net"):
    dot = Digraph(format="png")
    dot.attr(rankdir="LR")  # left-to-right layout

    # Thêm place: biểu diễn bằng circle, label là id hoặc name nếu có
    for p in places:
        pid = p.get("id")
        # lấy name nếu có
        name_el = p.find("./name/text")
        label = name_el.text if name_el is not None else pid
        # lấy số token nếu có
        token_el = p.find("./initialMarking/text")
        tokens = int(token_el.text) if token_el is not None else 0

        # hiện token bên cạnh label, ví dụ "P1 (2)"
        full_label = f"{label} ({tokens})"
        dot.node(pid, label=full_label, shape="circle")

    # Thêm transition: biểu diễn bằng hộp nhỏ (box)
    for t in transitions:
        tid = t.get("id")
        name_el = t.find("./name/text")
        label = name_el.text if name_el is not None else tid
        # transitions thường là rectangle or box with small width
        dot.node(tid, label=label, shape="box", width="0.2", height="0.2")

    # Thêm cung (arc) — source -> target
    for a in arcs:
        src = a.get("source")
        tgt = a.get("target")
        dot.edge(src, tgt)

    # Xuất file: petri_net.png
    dot.render(outname, view=False)  # tạo outname.png (và outname)
    print(f"Đã xuất: {outname}.png")


if __name__ == "__main__":
    places, transitions, arcs = parse_pnml(PNML_FILE)
    draw_petri(places, transitions, arcs, OUTFILE)
