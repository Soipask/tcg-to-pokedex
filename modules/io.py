from pathlib import Path
import os

def safe_open(path, mode="w", encoding="utf-8", max_attempts=100):
    path = Path(path)

    for i in range(max_attempts):
        if i == 0:
            candidate = path
        else:
            candidate = path.with_stem(f"{path.stem}_{i-1}")

        try:
            f = open(candidate, mode, encoding=encoding)
            print(f"Opening {candidate} for {mode}")
            return f

        except PermissionError:
            continue

    raise RuntimeError("Could not open any output file")

def seek_last_line(path):
    mode = 'rb'
    with open(path, mode) as f:
        try:  # catch OSError in case of a one line file 
            print(f"Opening {path} for {mode}")   
            f.seek(-2, os.SEEK_END)
            while f.read(1) != b'\n':
                f.seek(-2, os.SEEK_CUR)
        except OSError:
            f.seek(0)
        last_line = f.readline().decode()
    return last_line