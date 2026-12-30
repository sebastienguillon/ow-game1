"""The car of `w123.py` as a Parisian taxi (see taxi.py), with a Diesel engine. Run as in carkit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w123


if __name__ == "__main__":
    w123.export(taxi=True)
