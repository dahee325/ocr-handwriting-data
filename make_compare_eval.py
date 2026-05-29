import json
from pathlib import Path
from PIL import Image

Image.init()


BASE_DIR = Path(r"C:\Users\user\Desktop\인턴\vlmocr\handwriting data")

LABEL_DIR = BASE_DIR / "2.Validation" / "라벨링데이터" / "VL" / "라벨" / "HW-OCR" / "4.Validation" / "P.Paper" / "O.Form"
IMAGE_DIR = BASE_DIR / "2.Validation" / "원천데이터" / "VS" / "HW-OCR" / "4.Validation" / "P.Paper" / "O.Form"

OUTPUT_DIR = BASE_DIR / "processed" / "compare_eval"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_SAMPLES = 10 # 만들 샘플 개수

FRONT_MATTER = """---
primary_language: ko
is_rotation_valid: True
rotation_correction: 0
is_table: True
is_diagram: False
---

"""


def extract_bbox_text(json_path: Path) -> str:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    texts = []

    for box in data.get("bbox", []):
        text = box.get("data", "").strip()
        if text:
            texts.append(text)


    return " ".join(texts)


def find_matching_image(json_path: Path) -> Path | None:
    stem = json_path.stem

    for ext in [".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"]:
        image_path = IMAGE_DIR / f"{stem}{ext}"
        if image_path.exists():
            return image_path
        
    return None


def image_to_pdf(image_path: Path, pdf_path: Path):
    img = Image.open(image_path).convert("RGB")
    img.save(str(pdf_path), format="PDF", resolution=100.0)

def save_md_with_front_matter(md_path: Path, text: str):
    """
    md 파일 상단에 olmocr 학습용 front matter를 붙여서 저장
    """
    text = text.strip()
    final_text = FRONT_MATTER + text + "\n"

    md_path.write_text(final_text, encoding="utf-8")


json_files = sorted(LABEL_DIR.glob("*.json"))

print(f"JSON 개수: {len(json_files)}")

saved = 0

for json_path in json_files:
    if saved >=MAX_SAMPLES:
        break

    text = extract_bbox_text(json_path)

    if not text:
        print(f"[SKIP] 텍스트 없음: {json_path.name}")
        continue

    image_path = find_matching_image(json_path)

    if image_path is None:
        print(f"[SKIP] 매칭 이미지 없음: {json_path.name}")
        continue
    
    sample_name = f"eval_{saved + 1:04d}"

    pdf_path = OUTPUT_DIR / f"{sample_name}.pdf"
    md_path = OUTPUT_DIR / f"{sample_name}.md"

    image_to_pdf(image_path, pdf_path)
    save_md_with_front_matter(md_path, text)

    print(f"[SAVE] {sample_name}")
    print(f"    JSON : {json_path.name}")
    print(f"    IMAGE : {image_path.name}")
    print(f"    TEXT: {text[:80]}")


    saved += 1

print(f"\n완료: {saved}개 생성")