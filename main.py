"""Copy entry.png from this repo to /output/entry.png.

Stdlib only. The entry image is pre-rendered by gen_image.py and
committed to this repo; this script only copies it. It must not
import PIL or any sibling module: the grader runs it with
`python3 -P -s` in an environment without PIL.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"


def main():
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)


if __name__ == "__main__":
    main()
