from petrinet_model import Place, PetriNet, Transition, Arc
import xml.etree.ElementTree as ET
from typing import Dict, Set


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
