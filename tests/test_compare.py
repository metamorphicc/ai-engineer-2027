import json
import math
import unittest
from unittest.mock import patch

from compare import embed


class Embeddings(unittest.TestCase):
    @patch("compare.urlopen")
    def test_batch(self, request):
        result = request.return_value.__enter__.return_value
        result.read.return_value = b'{"embeddings":[[3,4],[1,0]]}'
        actual = embed(["a", "b"], "test")
        self.assertAlmostEqual(math.hypot(*actual[0]), 1)
        self.assertEqual(actual[1], [1, 0])
        for bad in [[], [[0, 0], [1, 1]], [[1], [1, 1]], [[1, 2]]]:
            result.read.return_value = json.dumps({"embeddings": bad}).encode()
            with self.assertRaises(ValueError):
                embed(["a", "b"], "test")
