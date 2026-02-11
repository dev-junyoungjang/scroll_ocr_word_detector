import difflib
import os
import time
import tkinter as tk

import mss
import pyautogui
import pytesseract
from PIL import Image

# Auto-detect Tesseract install path
_default_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(_default_path):
    pytesseract.pytesseract.tesseract_cmd = _default_path


class RegionSelector:
    """Lets the user draw a rectangle on a fullscreen overlay to pick a region."""

    def __init__(self):
        self.region = None
        self.start_x = 0
        self.start_y = 0

    def select(self):
        root = tk.Tk()
        root.attributes("-fullscreen", True)
        root.attributes("-topmost", True)
        root.attributes("-alpha", 0.3)
        root.configure(bg="black")

        canvas = tk.Canvas(root, cursor="cross", bg="black", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)

        rect_id = None

        def on_press(event):
            nonlocal rect_id
            self.start_x = event.x
            self.start_y = event.y
            rect_id = canvas.create_rectangle(
                self.start_x, self.start_y, self.start_x, self.start_y,
                outline="red", width=2
            )

        def on_drag(event):
            canvas.coords(rect_id, self.start_x, self.start_y, event.x, event.y)

        def on_release(event):
            x1 = min(self.start_x, event.x)
            y1 = min(self.start_y, event.y)
            x2 = max(self.start_x, event.x)
            y2 = max(self.start_y, event.y)
            if x2 - x1 > 10 and y2 - y1 > 10:
                self.region = (x1, y1, x2 - x1, y2 - y1)
            root.destroy()

        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)

        root.bind("<Escape>", lambda e: root.destroy())

        label = tk.Label(
            root, text="Click and drag to select the search region (Esc to cancel)",
            fg="white", bg="black", font=("Arial", 16)
        )
        label.place(relx=0.5, rely=0.05, anchor="center")

        root.mainloop()
        return self.region


def capture_region(region):
    """Capture a screenshot of the given region (x, y, w, h)."""
    x, y, w, h = region
    with mss.mss() as sct:
        monitor = {"left": x, "top": y, "width": w, "height": h}
        screenshot = sct.grab(monitor)
        return Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")


def ocr_image(image, lang="eng+kor"):
    """Run Tesseract OCR on a PIL image and return the recognized text."""
    return pytesseract.image_to_string(image, lang=lang)


def _normalize(s):
    """Normalize text for comparison: lowercase, underscores to spaces, collapse whitespace."""
    return " ".join(s.lower().replace("_", " ").split())


def find_text_on_screen(region, target, lang, threshold=0.8):
    """Capture the region and check if target text is present using fuzzy matching."""
    image = capture_region(region)
    text = ocr_image(image, lang=lang)
    target_norm = _normalize(target)
    text_norm = _normalize(text)

    # Exact substring match (after normalization)
    if target_norm in text_norm:
        return True, text, 1.0

    best_ratio = 0.0

    # Word-level sliding window
    target_words = target_norm.split()
    text_words = text_norm.split()
    window_size = len(target_words)

    if window_size > 0 and len(text_words) >= window_size:
        for j in range(len(text_words) - window_size + 1):
            chunk = " ".join(text_words[j:j + window_size])
            ratio = difflib.SequenceMatcher(None, target_norm, chunk).ratio()
            if ratio > best_ratio:
                best_ratio = ratio

    # Character-level sliding window (catches partial/merged OCR results)
    target_len = len(target_norm)
    if target_len > 0 and len(text_norm) >= target_len:
        margin = max(target_len // 3, 2)
        for size in range(target_len - margin, target_len + margin + 1):
            if size <= 0 or size > len(text_norm):
                continue
            for j in range(len(text_norm) - size + 1):
                chunk = text_norm[j:j + size]
                ratio = difflib.SequenceMatcher(None, target_norm, chunk).ratio()
                if ratio > best_ratio:
                    best_ratio = ratio
                    if best_ratio >= threshold:
                        return True, text, best_ratio

    return best_ratio >= threshold, text, best_ratio


def main():
    target = input("Enter the text to search for: ").strip()
    if not target:
        print("No search text provided. Exiting.")
        return

    lang = input("OCR language (default: eng+kor): ").strip()
    lang = lang if lang else "eng+kor"

    scroll_amount = input("Scroll amount per step (default: -1, negative=down): ").strip()
    scroll_amount = int(scroll_amount) if scroll_amount else -1

    max_scrolls = input("Max scroll attempts (default: 500): ").strip()
    max_scrolls = int(max_scrolls) if max_scrolls else 500

    delay = input("Delay between scrolls in seconds (default: 0.3): ").strip()
    delay = float(delay) if delay else 0.3

    threshold = input("Fuzzy match threshold 0.0-1.0 (default: 0.8): ").strip()
    threshold = float(threshold) if threshold else 0.8

    debug = input("Show OCR text each step? (y/N): ").strip().lower() == "y"

    print("\nSelect the screen region to search.")
    print("A transparent overlay will appear — click and drag to draw a rectangle.")
    time.sleep(1)

    selector = RegionSelector()
    region = selector.select()

    if region is None:
        print("No region selected. Exiting.")
        return

    x, y, w, h = region
    print(f"Region selected: x={x}, y={y}, w={w}, h={h}")
    print(f"OCR window height: {h}px (set scroll amount to ~{h // 3} to avoid skipping lines)")
    print(f"Searching for: \"{target}\" (lang={lang})")
    print(f"Scrolling {scroll_amount} per step, up to {max_scrolls} times...\n")

    # Move mouse to center of region so scrolls happen there
    center_x = x + w // 2
    center_y = y + h // 2
    pyautogui.moveTo(center_x, center_y)

    scroll_settle = 0.3  # seconds to wait for scroll animation to finish

    for i in range(1, max_scrolls + 1):
        # Scroll first, then wait for it to settle before OCR
        pyautogui.scroll(scroll_amount)
        time.sleep(scroll_settle)

        t0 = time.perf_counter()
        found, text, ratio = find_text_on_screen(region, target, lang, threshold)
        elapsed = time.perf_counter() - t0
        if found:
            print(f"[Scroll {i}] FOUND \"{target}\"! (match={ratio:.0%}, OCR took {elapsed:.2f}s)")
            print(f"OCR text:\n{text}")
            return
        else:
            print(f"[Scroll {i}] Not found. (best={ratio:.0%}, OCR took {elapsed:.2f}s) Scrolling...")
            if debug:
                print(f"OCR text:\n{text}")
            time.sleep(delay)

    print(f"\nText \"{target}\" not found after {max_scrolls} scrolls.")


if __name__ == "__main__":
    main()
