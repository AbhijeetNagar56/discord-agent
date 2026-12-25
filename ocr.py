import json
from pathlib import Path
import torch
import cv2
import easyocr

BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "config" / "bgmi" / "bgmi-points.json"

_reader = None


def get_reader(prefer_gpu: bool = True):
    """Lazily initialize and cache the EasyOCR reader."""
    global _reader
    if _reader is None:
        use_gpu = prefer_gpu and torch.cuda.is_available()
        _reader = easyocr.Reader(["en"], gpu=use_gpu)
    return _reader


with RULES_PATH.open(encoding="utf-8") as f:
    RULES = json.load(f)


def read_boxes(path):
    """Run OCR and return each text box with its centre point."""
    img = cv2.imread(str(path))
    if img is None:
        raise FileNotFoundError(path)
    h, w = img.shape[:2]
    # Enlarge first: small digits are read much better
    img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    h, w = img.shape[:2]
    boxes = []
    for pts, text, conf in get_reader().readtext(img, canvas_size=4000):
        x = sum(p[0] for p in pts) / 4
        y = sum(p[1] for p in pts) / 4
        boxes.append({"x": x, "y": y, "text": text.strip(), "conf": conf,
                      "x0": min(p[0] for p in pts),
                      "height": max(p[1] for p in pts) - min(p[1] for p in pts)})
    return boxes, img


def read_digit(img, box):
    """Re-read the number just left of a 'finishes' box, allowing digits only."""
    h, w = img.shape[:2]
    x0, y, bh = box["x0"], box["y"], box["height"]
    y1 = max(0, int(y - 0.6 * bh))
    y2 = min(h, int(y + 0.6 * bh))
    x1 = max(0, int(x0 - 1.3 * bh))
    x2 = min(w, int(x0 + 0.1 * bh))
    crop = img[y1:y2, x1:x2]
    if crop.size == 0:
        return ""
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    found = get_reader().recognize(gray, allowlist="0123456789", detail=0)
    return found[0].strip() if found else ""


def parse_screenshot(path):
    """Return a list of (rank, player, kills)."""
    boxes, img = read_boxes(path)
    h, w = img.shape[:2]
    rows = []
    for left, right in [(0, 0.52 * w), (0.52 * w, w)]:  # two result columns
        col = [b for b in boxes if left <= b["x"] < right]

        # Big rank numbers sit at the left edge of each column
        anchors = [b for b in col
                   if b["text"].isdigit() and b["x"] - left < 0.12 * w]

        for b in col:
            if "fin" not in b["text"].lower():
                continue
            same_line = [n for n in col if abs(n["y"] - b["y"]) < 0.025 * h]

            # The number may be in this box or in a small box just before it
            number = b["text"].lower().split("fin")[0].strip()
            used = b
            if not number:
                before = [n for n in same_line if 0 < b["x"] - n["x"] < 0.07 * w
                          and len(n["text"]) <= 2]
                if before:
                    used = before[0]
                    number = used["text"].lower()
            number = number.translate(str.maketrans("oil|!a", "011114"))

            names = [n for n in same_line
                     if 0.09 * w < n["x"] - left < used["x"] - left
                     and n is not used]
            name = " ".join(n["text"] for n in sorted(names, key=lambda n: n["x"]))
            name = name or f"unknown@{int(b['y'])}"

            # "finish" (singular) is only shown for exactly 1 kill
            if b["text"].lower().endswith("finish"):
                number = "1"
            elif not number.isdigit():
                number = read_digit(img, b)

            if not number.isdigit():
                print(f"CHECK: can't read kills for {name}: {b['text']!r}")
                number = "0"

            near = [a for a in anchors if abs(a["y"] - b["y"]) < 0.12 * h]
            if near:
                rank = int(min(near, key=lambda a: abs(a["y"] - b["y"]))["text"])
            else:
                # Missed rank digit: fill the gap between its neighbours
                above = [int(a["text"]) for a in anchors if a["y"] < b["y"]]
                below = [int(a["text"]) for a in anchors if a["y"] > b["y"]]
                if above and below and min(below) - max(above) == 2:
                    rank = max(above) + 1
                elif left == 0 and (not below or min(below) == 2):
                    rank = 1  # rank 1 is a badge icon
                else:
                    rank = None
            rows.append((rank, name, int(number)))
    return rows


def calculate(paths):
    teams = {}  # rank -> {player: kills}
    for path in paths:
        for rank, name, kills in parse_screenshot(path):
            if rank is None:
                print(f"CHECK: no rank found for {name} in {path}")
                continue
            teams.setdefault(rank, {})[name] = kills  # merges overlapping screenshots

    results = []
    for rank in sorted(teams):
        players = teams[rank]
        if len(players) > 4:
            print(f"CHECK: rank {rank} has {len(players)} players")
        kills = sum(players.values())
        placement = RULES["placement_points"].get(str(rank), 0)
        total = placement + kills * RULES["kill_points"]
        results.append((rank, list(players), kills, placement, total))
    return results


if __name__ == "__main__":
    sample_path = BASE_DIR / "data" / "bgmi" / "Screenshot 2.png"
    for rank, players, kills, placement, total in calculate([sample_path]):
        print(f"Rank {rank}: kills={kills} placement={placement} TOTAL={total}")
        print("   ", ", ".join(players))