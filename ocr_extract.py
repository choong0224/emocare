import fitz
import easyocr
import numpy as np

DOC_PATH = r"c:\FYP ##\Project I_Choong Yoong Sheng_23WMR14528.docx.pdf"
OUT_PATH = r"c:\FYP ##\ocr_output.txt"
MAX_PAGES = 8


def main() -> None:
    doc = fitz.open(DOC_PATH)
    reader = easyocr.Reader(["en", "ch_tra", "ch_sim"], gpu=False)
    pages_to_read = list(range(0, min(MAX_PAGES, doc.page_count)))
    results = []

    for i in pages_to_read:
        page = doc.load_page(i)
        pix = page.get_pixmap(dpi=200)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
            pix.height, pix.width, pix.n
        )
        if pix.n == 4:
            img = img[:, :, :3]
        text = reader.readtext(img, detail=0, paragraph=True)
        results.append((i + 1, "\n".join(text)))

    with open(OUT_PATH, "w", encoding="utf-8") as file:
        for page_num, text in results:
            file.write("\n" + "=" * 30 + "\n")
            file.write(f"PAGE {page_num}\n")
            file.write("=" * 30 + "\n")
            file.write(text[:8000] + "\n")


if __name__ == "__main__":
    main()
