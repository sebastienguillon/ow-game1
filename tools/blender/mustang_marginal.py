"""The 1967 Ford Mustang Hardtop from Le Marginal (1983, plate 9 TL 75): lowered, flared arches, hood scoop, twin Cibié grille lamps, wide deep-dish alloys. Run as in carkit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mustang


if __name__ == "__main__":
    mustang.export(marginal=True)
