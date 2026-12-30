"""The van of `trafic.py` as a breakdown van of SOS Dépannage. Run as in carkit.py.

Its livery is a picture that the game lays on the paint (tools/livery_sos.py). Here are only the beacon, the aerial, the plate and the pasted rear windows.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trafic


if __name__ == "__main__":
    trafic.export(sos=True)
