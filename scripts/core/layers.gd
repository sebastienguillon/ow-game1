class_name Layers
extends RefCounted
## Physics layer bits (named in Project Settings > Layer Names > 3D Physics).

const WORLD := 1        ## Ground, sidewalks, buildings, trees.
const VEHICLES := 2
const PLAYER := 4       ## The player on foot.
const PEDESTRIANS := 8
const DEBRIS := 16      ## Knocked-down pedestrians.
const EDGE := 32        ## The edge of the map, for everybody but the player (see Holodeck).
const LOOSE := 64       ## What a car has knocked over (PhoneBooths). Cars push it, but are not held up by it.
const TRAINS := 128     ## The trains beside the player's car (TrainBodies). Nobody but cars runs into them.
