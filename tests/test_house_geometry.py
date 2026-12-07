import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/astrofinancial-sensemaking/scripts'))
from house_geometry import classify


class HouseGeometryTests(unittest.TestCase):
    def test_whole_sign_wrap_and_lord(self):
        r = classify(359, {'Sun':0,'Mercury':359,'Jupiter':30})
        self.assertEqual(r['placements']['Sun']['house'],2)
        self.assertEqual(r['placements']['Mercury']['house'],1)
        self.assertEqual(r['houses'][0]['lord'],'Jupiter')
        self.assertEqual(r['houses'][0]['lord_house'],3)
        self.assertIsNone(r['houses'][1]['lord_house'])

    def test_quadrant_cusp_boundary(self):
        cusps = [(350+30*i)%360 for i in range(12)]
        r = classify(350, {'Mars':350,'Venus':20,'Moon':19.9999}, cusps)
        self.assertEqual(r['placements']['Mars']['house'],1)
        self.assertEqual(r['placements']['Venus']['house'],2)
        self.assertEqual(r['placements']['Moon']['house'],1)

    def test_invalid_geometry(self):
        for args in [(360,{'Sun':0}), (0,{'Sun':float('nan')}),
                     (0,{'sun':0,'Sun':1}), (0,{'Sun':0},[0]*12),
                     (0,{'Sun':0},[30*i+1 for i in range(12)]),
                     (0,{'Sun':True}), (0,{})]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                classify(*args)


if __name__ == '__main__':
    unittest.main()
