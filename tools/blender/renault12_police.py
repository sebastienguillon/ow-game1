"""The estate of `renault12.py` as a patrol car of the Paris police, black and white. Run as in carkit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import renault12


if __name__ == "__main__":
    renault12.export("renault12_police", estate=True, black=renault12.BLACK)
