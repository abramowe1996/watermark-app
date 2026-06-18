import os, time, subprocess
from PIL import Image, ImageDraw, ImageFont

# ==== НАСТРОЙКИ (задаёшь один раз) ====
INPUT_DIR  = "input"         # папка с исходными фото/видео
OUTPUT_DIR = "output"        # куда сохранять с водяным знаком
TEXT       = "© Мой бренд"   # текст знака
OPACITY    = 0.45            # прозрачность 0..1
SIZE       = 0.18            # размер = доля ширины (0..1)
MARGIN     = 0.04            # отступ от края (доля)
POSITION   = "br"            # tl tc tr  ml mc mr  bl bc br
COLOR      = (255, 255, 255) # цвет текста
WATCH      = True            # True = следить за папкой автоматически

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VID_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm"}

def place(bw, bh, ww, wh):
    m = int(MARGIN * min(bw, bh))
    x = m if POSITION[1] == "l" else bw - ww - m if POSITION[1] == "r" else (bw - ww) // 2
    y = m if POSITION[0] == "t" else bh - wh - m if POSITION[0] == "b" else (bh - wh) // 2
    return x, y

def watermark_image(src, dst):
    img = Image.open(src).convert("RGBA")
    bw, bh = img.size
    font_size = max(14, int(bw * SIZE * 0.16))
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except Exception:
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    box = d.textbbox((0, 0), TEXT, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    x, y = place(bw, bh, tw, th)
    a = int(255 * OPACITY)
    sw = max(1, font_size // 20)
    d.text((x, y), TEXT, font=font, fill=(0, 0, 0, a), stroke_width=sw, stroke_fill=(0, 0, 0, a))
    d.text((x, y), TEXT, font=font, fill=COLOR + (a,))
    Image.alpha_composite(img, layer).convert("RGB").save(dst, quality=92)

def watermark_video(src, dst):
    x = "w-tw-20" if POSITION[1] == "r" else "20" if POSITION[1] == "l" else "(w-tw)/2"
    y = "h-th-20" if POSITION[0] == "b" else "20" if POSITION[0] == "t" else "(h-th)/2"
    vf = f"drawtext=text='{TEXT}':fontcolor=white@{OPACITY}:fontsize=h*0.05:x={x}:y={y}"
    subprocess.run(["ffmpeg", "-y", "-i", src, "-vf", vf, "-codec:a", "copy", dst], check=True)

def process(name):
    src = os.path.join(INPUT_DIR, name)
    base, ext = os.path.splitext(name)
    ext = ext.lower()
    if ext in IMG_EXT:
        watermark_image(src, os.path.join(OUTPUT_DIR, base + "_wm" + ext))
        print("Фото:", name)
    elif ext in VID_EXT:
        watermark_video(src, os.path.join(OUTPUT_DIR, base + "_wm.mp4"))
        print("Видео:", name)

def run_once(done):
    for name in os.listdir(INPUT_DIR):
        if name not in done and os.path.isfile(os.path.join(INPUT_DIR, name)):
            try:
                process(name)
            except Exception as e:
                print("Ошибка:", name, e)
            done.add(name)

if __name__ == "__main__":
    os.makedirs(INPUT_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    done = set()
    run_once(done)
    print("Готово." if not WATCH else "Слежу за папкой input… (Ctrl+C — выход)")
    while WATCH:
        time.sleep(3)
        run_once(done)
