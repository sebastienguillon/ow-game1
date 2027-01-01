"""The edges of the slab at La Défense as they were in 1984, for outer_towns.py: the Avenue de la Division Leclerc in its trench between the CNIT and the towers in the east, the way that leads from its western
roadway around below the slab to the eastern one, and the sunken court at the foot of the CNIT that opens onto it.

Without walls here the ground ran down from the slab to the street as a slope of earth, and the street ended below it in a grey hump. Since 2011 a building covers the avenue north of z = -4315, and the scan has its roof, holes beside it and nothing below:
there the heights follow those of the register. The lines of the walls are read off the scan, where it steps down, and off the photo of 2000 to 2005, when all of this lay open. The map ends at z = -4400.

Places as in the game: x to the east, z to the south (m), heights above the sea.
"""
import numpy as np
from shapely.geometry import LineString, Polygon

import west

here = west.here
SLAB, EAST, COURT = 62.37, 57.55, 54.9                                   # the slab with the CNIT, that of the towers in the east, and the court
# The trench from its northern end: the western wall, the wall in the south with the way in below the slab, and the eastern wall. In between stands a tower.
_west = [(-7673.5, -4406.0), (-7671.8, -4379.0), (-7668.3, -4320.0), (-7667.2, -4300.0), (-7666.9, -4280.0), (-7669.3, -4262.0), (-7670.6, -4254.0), (-7659.3, -4248.8)]
_tower = [(-7657.0, -4261.0), (-7643.0, -4254.0), (-7633.0, -4244.0)]
_east = [(-7636.0, -4406.0), (-7633.0, -4398.0), (-7628.0, -4322.0), (-7623.3, -4305.0), (-7620.5, -4290.0), (-7619.0, -4268.0), (-7616.2, -4247.5), (-7573.0, -4227.0), (-7553.5, -4214.5), (-7549.5, -4220.0), (-7544.0, -4225.0), (-7536.0, -4220.5),
    (-7514.5, -4235.5), (-7506.0, -4237.2), (-7498.5, -4239.0), (-7490.0, -4247.6)]
_way_out = [(-7652.3, -4233.7), (-7641.3, -4227.7)]                      # between the tower and the shops
_court = [(-7694.5, -4257.0), (-7673.2, -4245.2), (-7690.0, -4211.3), (-7723.5, -4226.0), (-7723.5, -4241.5), (-7694.5, -4257.0)]      # all around: under the vault of the CNIT the scan only guesses
_corner = [(-7531.0, -4405.5), (-7524.0, -4406.0), (-7521.0, -4401.5), (-7494.5, -4389.5), (-7499.8, -4375.0), (-7499.8, -4357.0)]        # the slab of the eastern towers ends above the street
_terrace = [(-7592.5, -4440.0), (-7583.5, -4455.5), (-7566.0, -4448.5), (-7561.0, -4453.0)]        # and below it in the north a lower one
# The vault of the CNIT covers a part of the court. There is no house on it, nor on the slab along its walls (ground.classify), and the CNIT lays no floor of its own there (bake.py): that one takes its heights from too far away.
HALL = Polygon(here(*_court[:4], (-7744.0, -4233.0), (-7740.0, -4276.0), (-7692.0, -4276.0))).buffer(.45, join_style="mitre")
WALLS = [LineString(here(*q)) for q in (_west, _east, _way_out, _court, _corner, _terrace)]
# The way below the slab, with the court beside it: a row of outer_bridges.THROUGH. And what carries the slab there, up to the outer faces of these walls.
THROUGH = ((520949, 4.0, ((-7662.8, -4275.0), (-7664.0, -4264.0), (-7666.8, -4252.2), (-7669.3, -4246.0), (-7671.2, -4241.0), (-7670.2, -4236.0), (-7666.0, -4232.0), (-7660.0, -4229.6), (-7654.0, -4228.3), (-7648.0, -4231.3), (-7641.0, -4235.2), (-7633.0, -4237.5))),
    (520944, 5.0, ((-7669.0, -4239.5), (-7676.5, -4237.0), (-7690.0, -4231.5))))
CARRIED = Polygon(here((-7674.5, -4255.8), _west[-2], _west[-1], (-7656.0, -4247.0), *_way_out, (-7650.0, -4214.0), (-7668.0, -4222.0), (-7683.2, -4225.0), _court[1], (-7676.2, -4246.9))).buffer(.4, join_style="mitre")
# Heights, as a function of the place: the floor of the trench climbs towards the south.
_floor = lambda x, y: np.interp(6861800 - np.asarray(y, float), (-4406, -4379, -4320, -4300, -4280, -4260, -4250, -4240), (50.9, 51.4, 52.4, 52.7, 53.1, 53.5, 53.9, 54.15))
_flat = lambda z: lambda x, y: np.full(np.shape(x), z)
TRENCH = Polygon(here(*_west, *_tower, (-7618.0, -4244.0), *_east[6::-1]))
# The street south of the eastern wall, where the scan has a pit along the foot of it.
_street = Polygon(here((-7614.5, -4246.0), *_east[7:12], (-7534.0, -4207.0), (-7541.0, -4200.0), (-7552.0, -4197.0), (-7565.0, -4199.5), (-7602.0, -4220.5), (-7614.5, -4231.0)))
PLANES = [(Polygon(here(*_west[:3], _west[3], (-7686.0, -4300.0), (-7686.0, -4406.0))), _flat(SLAB)), (Polygon(here((-8142.0, -4200.0), (-8132.0, -4200.0), (-8131.0, -4178.0), (-8140.0, -4178.0))), lambda x, y: np.interp(np.asarray(y, float) - 6861800, (4178, 4200), (55.7, 55.35))), (Polygon(here(*_east[:5], (-7606.0, -4290.0), (-7606.0, -4406.0))), _flat(EAST)),
    (Polygon(here(*_west[-4:], (-7652.0, -4237.0), _way_out[0], _way_out[1], (-7642.0, -4215.0), (-7669.0, -4221.0), (-7683.0, -4224.0), _court[1], (-7680.0, -4262.0))), _flat(SLAB)),
    (Polygon(here((-7760.0, -4290.0), (-7686.0, -4290.0), (-7686.0, -4252.0), (-7683.0, -4224.0), (-7689.0, -4206.0), (-7728.0, -4222.0), (-7760.0, -4236.0))), _flat(SLAB)),
    (Polygon(here(*_corner, (-7531.0, -4357.0))), _flat(EAST)), (Polygon(here((-7600.0, -4416.0), (-7585.0, -4416.0), (-7553.0, -4400.0), (-7553.0, -4378.0), (-7570.0, -4376.0), (-7600.0, -4392.0))), _flat(EAST)),
    (Polygon(here((-7522.0, -4253.0), (-7503.0, -4253.0), (-7503.0, -4239.0), (-7514.0, -4236.5), (-7522.0, -4241.0))), _flat(EAST)), (Polygon(here(*_terrace, (-7550.0, -4440.0), (-7580.0, -4431.0))), _flat(51.6)),
    (_street, lambda x, y: np.interp(np.asarray(x, float) - 652000, (-7614, -7560, -7546, -7534), (54.1, 54.3, 54.1, 53.8))), (Polygon(here((-7626.3, -3889.5), (-7621.3, -3879.8), (-7627.6, -3873.2), (-7626.8, -3869.0), (-7621.8, -3864.1), (-7616.2, -3862.6), (-7606.0, -3846.0), (-7600.0, -3858.0), (-7606.0, -3907.0), (-7624.0, -3907.0))), lambda x, y: np.interp(np.asarray(y, float) - 6861800, (3880, 3906), (56.8, 54.3))),      # a deck over two streets at Puteaux
    (TRENCH, _floor), (Polygon(here(*_court)), _flat(COURT))]
# Pits that the scan has in the slab, over which one walks: round beds, the western court of the CNIT, which has no way out on our map, and the ground below towers, where it only guesses.
LEVELLED = [Polygon(here(*q)) for q in (((-7692.0, -4281.5), (-7674.0, -4281.5), (-7674.0, -4264.0), (-7692.0, -4264.0)), ((-7615.5, -4375.0), (-7597.0, -4375.0), (-7597.0, -4357.0), (-7615.5, -4357.0)),
    ((-7877.0, -4349.5), (-7904.0, -4314.5), (-7866.0, -4288.5), (-7825.0, -4288.0), (-7825.0, -4312.0), (-7852.0, -4340.0)),
    ((-7571.5, -4121.5), (-7537.0, -4109.0), (-7529.0, -4091.0), (-7529.0, -4053.0), (-7555.0, -4042.0), (-7608.0, -4066.5), (-7586.0, -4117.5)),
    ((-7641.5, -4023.0), (-7634.0, -4021.5), (-7623.0, -4026.0), (-7619.0, -4040.0), (-7627.0, -4047.5)))]
# The roadway up to both mouths of the way, and the court, where cars stood.
PAVING = [LineString(here((-7662.8, -4275.0), (-7664.0, -4264.0), (-7666.2, -4254.9))).buffer(3.2, cap_style="flat"), LineString(here((-7646.6, -4232.1), (-7641.0, -4235.2), (-7633.0, -4237.5))).buffer(3.2, cap_style="flat")]
SURE = [(LineString(here((-7645.0, -4406.0), (-7645.0, -4236.0))), 42.0), (LineString(here((-7725.0, -4237.0), (-7560.0, -4237.0))), 28.0)]
OPEN = {2276423927, 520951, 2012534069, 2012534073}                      # the roadways north of z = -4315, which lie below that building in the register
