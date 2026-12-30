"""The only automatic media input is one reviewed, opaque product screenshot."""
import hashlib
import re
import struct
import zlib

LIMIT = 1024 * 1024
SIGNATURE = b"\x89PNG\r\n\x1a\n"
COVER = re.compile(r"journal/assets/(loop-[0-9]{8}t[0-9]{6}z-[pf][0-9]+)\.png")


def digest(image):
    return hashlib.sha256(image).hexdigest()


def _chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))


def _opaque(line, first):
    # If all prior alpha samples were 255, the residuals for opaque alpha
    # are fixed for each PNG filter, including the left and top boundaries.
    mode = line[0]
    left = (255, 255, 255 if first else 0, 255 if first else 128, 255 if first else 0)
    rest = (255, 0, 255 if first else 0, 128 if first else 0, 0)
    alpha = line[4::4]
    return alpha[0] == left[mode] and alpha[1:] == bytes([rest[mode]]) * (len(alpha)-1)


def clean(data):
    """Validate a bounded 8-bit RGB(A) PNG and repack only its pixel data."""
    if not isinstance(data, bytes) or len(data) > LIMIT or not data.startswith(SIGNATURE):
        return None
    pos = len(SIGNATURE)
    header = None
    stream = bytearray()
    while pos + 12 <= len(data):
        size, tag = struct.unpack_from(">I4s", data, pos)
        end = pos + 12 + size
        if end > len(data):
            return None
        payload = data[pos+8:end-4]
        if zlib.crc32(tag + payload) != struct.unpack_from(">I", data, end-4)[0]:
            return None
        pos = end
        if header is None:
            if tag != b"IHDR" or size != 13:
                return None
            header = payload
            w, h, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", header)
            if (not 160 <= w <= 1920 or not 120 <= h <= 1920 or w*h > 2200000
                    or depth != 8 or color not in (2, 6) or compression or filtering or interlace):
                return None
        elif tag == b"IDAT":
            stream.extend(payload)
        elif tag == b"IEND":
            if size or pos != len(data) or not stream:
                return None
            break
        elif not re.fullmatch(b"[a-z][a-zA-Z]{3}", tag) or tag in (b"tRNS", b"acTL", b"fcTL", b"fdAT"):
            return None
        # All other ancillary data, including text and profiles, is discarded.
    else:
        return None
    stride = w * (4 if color == 6 else 3) + 1
    decoder = zlib.decompressobj()
    try:
        rows = decoder.decompress(stream, h * stride + 1)
    except zlib.error:
        return None
    if len(rows) != h*stride or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        return None
    for offset in range(0, len(rows), stride):
        if rows[offset] > 4 or (color == 6 and not _opaque(rows[offset:offset+stride], offset == 0)):
            return None
    image = SIGNATURE + _chunk(b"IHDR", header) + _chunk(b"IDAT", zlib.compress(rows)) + _chunk(b"IEND", b"")
    return image if len(image) <= LIMIT else None


def candidate(product):
    file = product / "journal.png"
    try:
        if file.is_symlink() or not file.is_file() or file.stat().st_nlink != 1:
            return None
        with file.open("rb") as source:
            return clean(source.read(LIMIT + 1))
    except OSError:
        return None
