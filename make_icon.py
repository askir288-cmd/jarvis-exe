import struct
import zlib

def create_helmet_ico(filename="jarvis.ico"):
    w, h = 64, 64
    pixels = bytearray(w * h * 4)

    def set_px(x, y, r, g, b, a=255):
        if 0 <= x < w and 0 <= y < h:
            idx = (y * w + x) * 4
            pixels[idx:idx+4] = bytes([r, g, b, a])

    for y in range(h):
        for x in range(w):
            nx = (x - w / 2) / (w * 0.36)
            ny = (y - h / 2) / (h * 0.44)
            # Контур шлема (сужается к подбородку)
            width_mod = 1.0 - max(0, ny) * 0.28
            dist = (nx / width_mod) ** 2 + ny ** 2

            if dist <= 1.0:
                # Тёмно-красная броня
                r, g, b = 175, 22, 22
                # Золотая лицевая маска
                if -0.65 <= ny <= 0.78 and abs(nx) <= 0.68 * width_mod:
                    if not (ny < -0.35 and abs(nx) < 0.25): # Вырез на лбу
                        r, g, b = 235, 185, 45
                # Светящиеся голубые глаза
                if -0.14 <= ny <= -0.02 and 0.16 <= abs(nx) <= 0.56:
                    r, g, b = 0, 245, 255
                # Линия рта
                if 0.48 <= ny <= 0.54 and abs(nx) <= 0.38:
                    r, g, b = 60, 15, 15
                # Неоновая обводка по краю
                if dist > 0.88:
                    r, g, b = 0, 240, 255
                set_px(x, y, r, g, b, 255)

    # Упаковываем в валидный PNG внутри ICO (поддерживается всеми версиями Windows)
    raw_rows = b"".join(b"\x00" + pixels[y*w*4:(y+1)*w*4] for y in range(h))
    compressed = zlib.compress(raw_rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png_data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")

    ico_header = struct.pack("<HHH", 0, 1, 1)
    ico_entry = struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(png_data), 22)

    with open(filename, "wb") as f:
        f.write(ico_header + ico_entry + png_data)

if __name__ == "__main__":
    create_helmet_ico()
