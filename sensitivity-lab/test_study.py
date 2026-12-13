import math
import unittest
from study import study,optimize,ishigami

class NativeStudyTests(unittest.TestCase):
    def test_ishigami_analytic_indices(self):
        r=study(ishigami,["x1","x2","x3"],[[-math.pi,math.pi]]*3,n=2048)
        self.assertEqual(r["evaluations"],2048*5)
        for row,s,t in zip(r["parameters"],[.3139,.4424,0],[.5576,.4424,.2437]):
            self.assertAlmostEqual(row["S1"],s,delta=.06)
            self.assertAlmostEqual(row["ST"],t,delta=.06)
    def test_morris_screening(self):
        r=study(lambda x:x[0]+4*x[1],["a","b"],[[0,1]]*2,method="morris",n=32)
        self.assertEqual(r["evaluations"],96)
        self.assertAlmostEqual(r["parameters"][0]["mu_star"],1)
        self.assertAlmostEqual(r["parameters"][1]["mu_star"],4)
    def test_repeatable(self):
        args=(lambda x:x[0]+2*x[1],["a","b"],[[0,1]]*2)
        self.assertEqual(study(*args,n=128),study(*args,n=128))
    def test_invalid_budget(self):
        with self.assertRaises(ValueError):study(lambda x:x[0],["a"],[[0,1]],n=15)
    def test_nonfinite_model(self):
        with self.assertRaises(ValueError):study(lambda x:float("nan"),["a"],[[0,1]],n=16)
    def test_duplicate_names(self):
        with self.assertRaises(ValueError):study(lambda x:1,["a","a"],[[0,1]]*2,n=16)
    def test_optimization(self):
        r=optimize(lambda x:(x[0]-.3)**2+(x[1]+.4)**2,["x","y"],[[-2,2]]*2)
        self.assertLess(r["objective"],1e-8)
        self.assertGreater(r["evaluations"],0)
