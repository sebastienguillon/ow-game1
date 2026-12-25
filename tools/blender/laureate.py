"""Later five-door hatch, built on the common first series body."""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r5


if __name__ == "__main__":
    r5.export(five=True)
