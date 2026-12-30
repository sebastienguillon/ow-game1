"""The car of `porsche911.py` with its roof taken off. Run as in carkit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import porsche911


if __name__ == "__main__":
    porsche911.export("porsche911_open", lifted=True)
