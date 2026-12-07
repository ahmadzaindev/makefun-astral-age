"""Astral Age Sprint — hand in the sheet of stills.

The video itself (video.mp4, made by make_video.py on the entrant's
machine) sits in this repository beside keyframes.jpg, the sheet of
8 stills taken from it with the brief's exact ffmpeg commands. This
program, the one make.fun runs, copies that sheet to /output/entry.png
and prints the path.
"""

import os
import shutil


def main():
    out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                       "entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "keyframes.jpg"), out)
    assert os.path.getsize(out) <= 1_048_576, "gate: sheet over 1 MiB"
    assert os.path.getsize(out) > 0, "gate: sheet is empty"
    print(out)
    print("sheet bytes:", os.path.getsize(out))


if __name__ == "__main__":
    main()
