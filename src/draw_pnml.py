import os
os.environ["PATH"] += os.pathsep + r"G:\Documents\Mô hình hóa\mo-hinh-hoa-toan-hoc-BTL-main\Graphviz-14.0.4-win64\bin"
import xml.etree.ElementTree as ET
from graphviz import Digraph

# Thư mục chứa file PNML
PNML_DIR = "test"
# Thư mục lưu ảnh
IMG_DIR = "images"
os.makedirs(IMG_DIR, exist_ok=True)


def parse_pnml(fn):
    """
    Phân tích một file PNML và trả về danh sách places, transitions, arcs
    """
    tree = ET.parse(fn)
    root = tree.getroot()
    net = root.find(".//net")
    page = net.find("page") if net is not None else None
    container = page if page is not None else (net if net is not None else root)

    places = container.findall("place")
    transitions = container.findall("transition")
    arcs = container.findall("arc")
    return places, transitions, arcs


def draw_petri(places, transitions, arcs, outname_path):
    """
    Vẽ Petri net và lưu ảnh ra outname_path.png
    """
    dot = Digraph(format="png")
    dot.attr(rankdir="LR")  # left-to-right layout

    # Thêm place
    for p in places:
        pid = p.get("id")
        token_el = p.find("./initialMarking/text")
        tokens = int(token_el.text) if token_el is not None else 0
        dot.node(pid, label=f"{pid} ({tokens})", shape="circle")

    # Thêm transition
    for t in transitions:
        tid = t.get("id")
        dot.node(tid, label=tid, shape="box", width="0.2", height="0.2")

    # Thêm cung
    for a in arcs:
        src = a.get("source")
        tgt = a.get("target")
        dot.edge(src, tgt)

    # Render ảnh
    dot.render(outname_path, view=False)
    print(f"Đã xuất: {outname_path}.png")


def draw_all_pnml():
    """
    Duyệt tất cả file .pnml trong PNML_DIR và vẽ ảnh sang IMG_DIR
    """
    pnml_files = [f for f in os.listdir(PNML_DIR) if f.endswith(".pnml")]
    if not pnml_files:
        print(f"Không tìm thấy file .pnml trong '{PNML_DIR}'")
        return

    for fn in pnml_files:
        file_path = os.path.join(PNML_DIR, fn)
        places, transitions, arcs = parse_pnml(file_path)
        # Lấy tên file không có đuôi để đặt tên ảnh
        name = os.path.splitext(fn)[0]
        outname_path = os.path.join(IMG_DIR, name)
        draw_petri(places, transitions, arcs, outname_path)


if __name__ == "__main__":
    draw_all_pnml()