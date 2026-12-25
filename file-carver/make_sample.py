"""Create sample.img: 1 MB of filler with a PNG and a PDF hidden inside it."""
import struct
import zlib


def png():
    def chunk(name, body):
        return struct.pack("!I", len(body)) + name + body + struct.pack("!I", zlib.crc32(name + body))
    rows = b"".join(b"\0" + b"\x20\x80\xc0" * 32 for _ in range(32))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack("!IIBBBBB", 32, 32, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def pdf():
    objects = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
               b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>"]
    output, offsets = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(output))
        output += b"%d 0 obj%s endobj\n" % (number, body)
    table = len(output)
    output += b"xref\n0 4\n0000000000 65535 f \n"
    output += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    return output + b"trailer<</Size 4/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % table


def build():
    image = bytearray(b"\x00\x55\xaa\x11" * 262_144)
    for offset, content in ((102_400, png()), (512_000, pdf())):
        image[offset:offset + len(content)] = content
    return bytes(image)


if __name__ == "__main__":
    with open("sample.img", "wb") as handle:
        handle.write(build())
    print("Created sample.img")
