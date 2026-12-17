# Cone routes

Trace four nonintersecting arms from one open pixel to the four edges of a
rectangular bitmap. Each step moves one pixel toward its target edge and
at most one laterally. At depth d, displacement from the initial axis
cannot exceed floor(d × slope). An exact slope in [0,1) keeps different
arms disjoint except for the shared origin. The default is one half.

Python 3.10+, standard library only, MIT license. Coordinates are zero-based
(row, column); # marks open pixels, . blocked ones. Each returned path
includes both the starting pixel and the edge pixel. If any arm is
impossible, connect returns None.

    >>> from cone_routes import Mask
    >>> board = Mask(["###","###","###","###","#.#"])
    >>> board.connect(2, 1).down
    ((2, 1), (3, 1), (4, 0))
    >>> board.connect(2, 1, slope=0) is None
    True

Rows and columns are cached as integer bitsets. An arm computes its
reachable frontier by shifting the previous frontier by −1, 0 or 1 and
intersecting with both the layer and the expanding lateral window. It
then follows surviving predecessors backwards. This avoids enumerating
paths. One query visits at most twice the sum of the image dimensions
in layers. Bitset operations take time linear in their word width; the
stored layers occupy O(height × width) bits plus container overhead.

Run python -m unittest -q and python -m doctest README.md cone_routes.py.
