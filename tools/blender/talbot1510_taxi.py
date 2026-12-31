"""The car of `talbot1510.py` as a Parisian taxi (see taxi.py): the plain GL of 1980 with steel wheels and grey bumpers. Run as in carkit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import talbot1510


if __name__ == "__main__":
    talbot1510.export(taxi=True)
