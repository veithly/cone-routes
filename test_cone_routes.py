import random
import unittest
from fractions import Fraction
from itertools import product
from cone_routes import Mask


def oracle(lines, i, j, slope):
    def arm(a, b, h, w, flip, step):
        def visit(d, y):
            x = a + step * d
            if not 0 <= x < h:
                return True
            if not 0 <= y < w or abs(b-y) > d*slope:
                return False
            if (lines[y][x] if flip else lines[x][y]) != "#":
                return False
            return any(visit(d+1, y+u) for u in (-1, 0, 1))
        return visit(0, b)
    n, m = len(lines), len(lines[0])
    return all(arm(i,j,n,m,False,s) and arm(j,i,m,n,True,s) for s in (-1,1))


class TestRoutes(unittest.TestCase):
    def compare(self, lines, row, col, slope):
        n, m = len(lines), len(lines[0])
        result = Mask(lines).connect(row,col,slope)
        self.assertEqual(result is not None, oracle(lines,row,col,slope))
        if not result:
            return
        seen = set()
        arms = ((result.up,-1,0,row+1), (result.down,1,0,n-row),
                (result.left,0,-1,col+1), (result.right,0,1,m-col))
        for arm, u, v, size in arms:
            self.assertEqual(len(arm),size)
            self.assertEqual(arm[0],(row,col))
            for depth,(x,y) in enumerate(arm):
                self.assertTrue(0<=x<n and 0<=y<m)
                self.assertEqual(lines[x][y],"#")
                self.assertEqual(u*(x-row)+v*(y-col),depth)
                self.assertLessEqual(abs(v*(x-row)-u*(y-col)),depth*slope)
                if depth:
                    a,b=arm[depth-1]
                    self.assertLessEqual(max(abs(a-x),abs(b-y)),1)
                    self.assertNotIn((x,y),seen)
                seen.add((x,y))
        self.assertEqual(len(seen),n+m-1)

    def test_small(self):
        for bits in product("#.",repeat=9):
            lines=["".join(bits[k:k+3]) for k in range(0,9,3)]
            for i,j in product(range(3),repeat=2):
                self.compare(lines,i,j,Fraction(1,2))

    def test_random_rectangles(self):
        rng=random.Random(21)
        for _ in range(1000):
            h,w=rng.randint(1,9),rng.randint(1,10)
            lines=["".join(rng.choices("###.",k=w)) for _ in range(h)]
            self.compare(lines,rng.randrange(h),rng.randrange(w),
                         rng.choice([0,Fraction(1,3),Fraction(3,4),Fraction(6,7)]))

    def test_single_pixel(self):
        self.compare(["#"],0,0,0)
        self.compare(["."],0,0,0)

    def test_detour(self):
        m=Mask(["###","###","###","###","#.#"])
        self.assertIsNone(m.connect(2,1,0))
        self.assertEqual(m.connect(2,1).down,((2,1),(3,1),(4,0)))

    def test_wide(self):
        self.compare(["#"*145]*3,1,110,0)

    def test_bad_shape(self):
        for lines in ([],[""],[".#","."],["a"],[2]):
            with self.assertRaises(ValueError):
                Mask(lines)

    def test_bad_queries(self):
        a=Mask(["#"])
        for slope in (-1,1,0.5,True):
            with self.assertRaises(ValueError):
                a.connect(0,0,slope)
        with self.assertRaises(IndexError):
            a.connect(-1,0)
        with self.assertRaises(TypeError):
            a.connect(0,False)
