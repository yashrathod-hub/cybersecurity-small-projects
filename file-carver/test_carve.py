import unittest
from carve import carve
from make_sample import build, pdf, png


class CarveTests(unittest.TestCase):
    def test_files_come_back_byte_for_byte(self):
        image = build()
        found = carve(image)
        self.assertEqual([(kind, start) for kind, start, _ in found],
                         [("png", 102_400), ("pdf", 512_000)])
        self.assertEqual([image[start:end] for _, start, end in found], [png(), pdf()])

    def test_edited_pdf_keeps_its_last_part(self):
        edited = pdf() + b"\nnew part\n%%EOF"
        self.assertEqual(carve(edited), [("pdf", 0, len(edited))])

    def test_two_pdfs_are_kept_apart(self):
        self.assertEqual(len(carve(pdf() + bytes(100) + pdf())), 2)

    def test_jpeg_thumbnail_does_not_end_the_photo(self):
        thumbnail = b"\xff\xd8\xff\xd9"
        photo = (b"\xff\xd8\xff\xe1" + (2 + len(thumbnail)).to_bytes(2, "big") + thumbnail
                 + b"\xff\xda\x00\x02" + b"image data" + b"\xff\xd9")
        self.assertEqual(carve(photo + bytes(50)), [("jpg", 0, len(photo))])

    def test_file_with_no_end_is_skipped(self):
        self.assertEqual(carve(png()[:-8] + bytes(50)), [])


if __name__ == "__main__":
    unittest.main()
