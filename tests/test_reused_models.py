"""Behavioral regressions for the two repaired user-supplied implementations."""
import importlib.util
from pathlib import Path
import unittest

TRIAL = Path(__file__).resolve().parents[1] / 'docs/trials/bilingual-0.1.0'


def load(path):
    spec = importlib.util.spec_from_file_location('trial_model', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.concentration


class ReusedModelTests(unittest.TestCase):
    def test_repaired_models_restore_parameter_response_and_boundaries(self):
        supplied = load(TRIAL / 'inputs/supplied_model.py')
        # Verify that the fixture still exposes the parameter-ignoring defect.
        self.assertEqual(supplied(4, 0), supplied(4, 1))
        anchors = {0: 80, 1: 29.430355293715387,
                   2: 10.826822658929016, 4: 1.4652511110987343}
        for locale in ('en', 'ru'):
            model = load(TRIAL / 'post-fix' / f'{locale}-reuse/model.py')
            with self.subTest(locale=locale):
                for t, expected in anchors.items():
                    self.assertAlmostEqual(model(t, 0), 80, places=11)
                    self.assertAlmostEqual(model(t, 1), expected, places=11)
                    self.assertAlmostEqual(model(t, .5), supplied(t, .5), places=11)
                response = [model(4, k/10) for k in range(11)]
                self.assertTrue(all(a > b for a, b in zip(response, response[1:])))
                self.assertTrue(all(model(0, k/10) == 80 for k in range(11)))


if __name__ == '__main__':
    unittest.main()
