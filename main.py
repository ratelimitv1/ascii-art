"""
ASCII Art Generator - Converts images to ASCII art in terminal.
"""

import os
import sys
from datetime import datetime

try:
    from PIL import Image
except ImportError:
    print("Install Pillow: pip install Pillow")
    sys.exit(1)

from colorama import Fore, Style, init
init()

# ─────────────────────────────────────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────────────────────────────────────
ASCII_CHARS_DETAILED = "@%#*+=-:. "
ASCII_CHARS_SIMPLE = "#@&$%?!. "
ASCII_CHARS_BLOCKS = "##@@&&$$%%??!!.. "
DEFAULT_WIDTH = 100

# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def get_timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")

def log(log_type: str, message: str):
    timestamp = get_timestamp()
    if log_type == "COP":
        tag = f"{Fore.GREEN}COP{Style.RESET_ALL}"
    elif log_type == "DBG":
        tag = f"{Fore.RED}DBG{Style.RESET_ALL}"
    elif log_type == "WAR":
        tag = f"{Fore.YELLOW}WAR{Style.RESET_ALL}"
    elif log_type == "INF":
        tag = f"{Fore.BLUE}INF{Style.RESET_ALL}"
    elif log_type == "SYS":
        tag = f"{Fore.MAGENTA}SYS{Style.RESET_ALL}"
    else:
        tag = f"{Fore.WHITE}{log_type}{Style.RESET_ALL}"
    print(f"{Fore.WHITE}{timestamp}{Style.RESET_ALL}  {tag}  {Fore.WHITE}{message}{Style.RESET_ALL}")

# ─────────────────────────────────────────────────────────────────────────────
#  CONVERTER
# ─────────────────────────────────────────────────────────────────────────────
def image_to_ascii(image_path: str, width: int, charset: str, invert: bool = False) -> str:
    try:
        img = Image.open(image_path)
    except Exception as e:
        log("DBG", f"Cannot open image | {str(e)[:40]}")
        return ""

    # Calculate height maintaining aspect ratio (terminal chars are ~2:1)
    aspect_ratio = img.height / img.width
    height = int(width * aspect_ratio * 0.5)

    # Resize and convert to grayscale
    img = img.resize((width, height))
    img = img.convert("L")

    pixels = img.getdata()

    if invert:
        charset = charset[::-1]

    # Map pixels to characters
    ascii_str = ""
    for i, pixel in enumerate(pixels):
        char_idx = int(pixel / 256 * len(charset))
        char_idx = min(char_idx, len(charset) - 1)
        ascii_str += charset[char_idx]
        if (i + 1) % width == 0:
            ascii_str += "\n"

    return ascii_str

def image_to_colored_ascii(image_path: str, width: int, charset: str) -> str:
    try:
        img = Image.open(image_path)
    except Exception as e:
        log("DBG", f"Cannot open image | {str(e)[:40]}")
        return ""

    aspect_ratio = img.height / img.width
    height = int(width * aspect_ratio * 0.5)

    img = img.resize((width, height))
    img_rgb = img.convert("RGB")
    img_gray = img.convert("L")

    pixels_rgb = list(img_rgb.getdata())
    pixels_gray = list(img_gray.getdata())

    ascii_str = ""
    for i, (pixel_rgb, pixel_gray) in enumerate(zip(pixels_rgb, pixels_gray)):
        char_idx = int(pixel_gray / 256 * len(charset))
        char_idx = min(char_idx, len(charset) - 1)
        r, g, b = pixel_rgb
        ascii_str += f"\033[38;2;{r};{g};{b}m{charset[char_idx]}"
        if (i + 1) % width == 0:
            ascii_str += "\033[0m\n"

    return ascii_str + "\033[0m"

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    if os.name == "nt":
        os.system("")

    os.system('cls' if os.name == 'nt' else 'clear')
    print("")

    log("SYS", "ASCII Art Generator")
    print("")

    # Image path
    image_path = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Image path: ").strip().strip('"')
    if not image_path or not os.path.exists(image_path):
        log("DBG", "File not found")
        return

    # Width
    try:
        width_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Width in chars (Default: {DEFAULT_WIDTH}): ").strip()
        width = int(width_input) if width_input else DEFAULT_WIDTH
    except ValueError:
        width = DEFAULT_WIDTH

    # Mode
    print("")
    print(f"{Fore.LIGHTBLACK_EX}  Modes:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}  1 - Grayscale ASCII{Style.RESET_ALL}")
    print(f"{Fore.WHITE}  2 - Colored ASCII (RGB){Style.RESET_ALL}")
    print(f"{Fore.WHITE}  3 - Inverted{Style.RESET_ALL}")
    print("")

    mode = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Select mode (Default: 1): ").strip()

    # Charset
    charset_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Charset - (1) Detailed, (2) Simple, (3) Blocks (Default: 1): ").strip()
    if charset_input == "2":
        charset = ASCII_CHARS_SIMPLE
    elif charset_input == "3":
        charset = ASCII_CHARS_BLOCKS
    else:
        charset = ASCII_CHARS_DETAILED

    print("")
    log("INF", f"Converting | {width}x chars")
    print("")

    if mode == "2":
        result = image_to_colored_ascii(image_path, width, charset)
    elif mode == "3":
        result = image_to_ascii(image_path, width, charset, invert=True)
    else:
        result = image_to_ascii(image_path, width, charset)

    if result:
        print(result)

        # Save option
        print("")
        save = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Save to file? (y/n): ").strip().lower()
        if save == "y":
            os.makedirs("output", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = f"output/ascii_{timestamp}.txt"
            # Strip ANSI codes for file save
            import re
            clean = re.sub(r'\033\[[^m]*m', '', result)
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(clean)
            log("COP", f"Saved | {out_path}")
    else:
        log("DBG", "Conversion failed")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("")
        log("WAR", "Interrupted")
