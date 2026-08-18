"""
Download the 56 standard Solomon 100-customer VRPTW instances.

Source:
https://www.sintef.no/projectweb/top/vrptw/100-customers/

The script uses the public mirror hosted by the University of Glasgow.
It is provided only to make the benchmark extension reproducible.
"""
from pathlib import Path
from urllib.request import urlopen

BASE = "https://www.dcs.gla.ac.uk/~pat/cpM/minizincCPM/vrp/solomon/"
NAMES = [
    *[f"c1{i:02d}" for i in range(1,10)],
    *[f"c2{i:02d}" for i in range(1,9)],
    *[f"r1{i:02d}" for i in range(1,13)],
    *[f"r2{i:02d}" for i in range(1,12)],
    *[f"rc1{i:02d}" for i in range(1,9)],
    *[f"rc2{i:02d}" for i in range(1,9)],
]
OUT = Path(__file__).resolve().parents[1] / "data" / "solomon"

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        path = OUT / f"{name.upper()}.txt"
        if path.exists():
            continue
        with urlopen(BASE + f"{name}.txt", timeout=30) as r:
            path.write_bytes(r.read())
        print("downloaded", path.name)

if __name__ == "__main__":
    main()
