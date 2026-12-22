class_name Layers
extends RefCounted
## Physics layer bits (named in Project Settings > Layer Names > 3D Physics).

const WORLD := 1        ## Ground, sidewalks, buildings, trees.
const VEHICLES := 2
const PLAYER := 4       ## The player on foot.
const PEDESTRIANS := 8
const DEBRIS := 16      ## Knocked-down pedestrians.
