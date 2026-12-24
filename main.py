"""The White Flag Is Not a Confession.

Entry program for the make.fun competition "The Cat Clearly Did Not
Knock Over That Mug". It writes the square picture to /output/entry.png:
a grey cat in a crooked party hat holding a tiny white surrender flag,
sitting calmly beside a toppled teal mug, a glossy coffee spill and a
trail of wet paw prints, wearing its most convincing innocent face.

Before writing, the program checks the competition gate itself: the
picture must be a whole JPEG, exactly 1024 by 1024 pixels and at most
1 MiB. The JPEG dimensions are read from the file's start-of-frame
marker with the standard library only, so the check runs anywhere.
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "artwork.jpg")
TARGET = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) from a JPEG's start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("artwork.jpg is not a JPEG file")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG marker at byte {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        if marker == 0xD9:  # end of image before any frame
            break
        segment = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + segment
    raise ValueError("no start-of-frame marker found in artwork.jpg")


def check_gate(path: str) -> tuple[int, int, int]:
    """Verify size cap and dimensions; return (bytes, width, height)."""
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB gate")
    width, height = jpeg_dimensions(data)
    if (width, height) != EXPECTED:
        raise ValueError(f"picture is {width}x{height}, gate wants 1024x1024")
    return len(data), width, height


def main() -> None:
    size, width, height = check_gate(SOURCE)
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    written = os.path.getsize(TARGET)
    if written != size:
        raise IOError(f"wrote {written} bytes, expected {size}")
    print(f"wrote {TARGET}: {written} bytes, {width}x{height} JPEG, gate ok")


if __name__ == "__main__":
    main()
