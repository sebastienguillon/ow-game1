"""The van of `renault4_f4.py` in the service of the French post office. Run as in carkit.py."""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import renault4_f4


if __name__ == "__main__":
    renault4_f4.export(livery=True)
