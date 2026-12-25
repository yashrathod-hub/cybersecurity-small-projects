# File carver

Recovers JPEG, PNG and PDF files from a raw disk image, including deleted files whose data is still there.

Deleting a file usually leaves its contents on the disk. The script ignores the file system and looks for the bytes that mark the start and end of each file type. PhotoRec works on the same idea and supports far more types.

## Run it

```
python make_sample.py
python carve.py sample.img recovered
```

Output:

```
0000102400.png  99 bytes  sha256 f43181712589af20...
0000512000.pdf  305 bytes  sha256 1a2b31d988b1c379...
2 files recovered to recovered
```

Each file is named after its position in the image. `report.csv` holds the position, size and SHA-256 hash of each one. The image is opened read-only.

## Limits

- Files stored in several pieces come out damaged.
- Original names and dates are lost, because the file system kept them.
- JPEG images inside a PDF are also saved as separate files.
- A damaged file may be missed or cut short, so open each result to check it.
