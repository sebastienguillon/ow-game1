"""The car of `peugeot504.py` as a Parisian taxi (see taxi.py), with a Diesel engine. Run as in carkit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import peugeot504


if __name__ == "__main__":
    peugeot504.export(taxi=True)
