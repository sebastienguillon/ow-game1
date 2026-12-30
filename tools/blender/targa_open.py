"""The car of `targa.py` with its roof taken off. Run as in carkit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import targa


if __name__ == "__main__":
    targa.export("targa_open", lifted=True)
