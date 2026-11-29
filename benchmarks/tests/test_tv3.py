import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'benchmarks'))
from run_all import parse_mapd_locations, run_lifelong_json_command, run_with_peak_mem
from lifelong_validation import validate_task_log
from stats_eval import median_iqr, mann_whitney_u_pvalue
from hardware import capture_hardware


class TV3Tests(unittest.TestCase):
    def test_statistics(self):
        self.assertEqual(median_iqr([1, 2, 3, 4, np.nan, np.inf]), (2.5, 1.5))
        self.assertTrue(np.isnan(median_iqr([])[0]))
        self.assertEqual(mann_whitney_u_pvalue(np.ones(10), np.ones(10)), 1)
        self.assertLess(mann_whitney_u_pvalue(np.arange(10), np.arange(10)+100), .05)
        self.assertIsNone(mann_whitney_u_pvalue([1], [2]))

    def test_resources(self):
        proc, _, peak = run_with_peak_mem([sys.executable, '-c', 'x=bytearray(1024*1024)'], 5)
        self.assertEqual(proc.returncode, 0)
        if Path('/usr/bin/time').exists():
            self.assertGreater(peak, 0)
        proc, _, _ = run_with_peak_mem([sys.executable, '-c', 'import time; time.sleep(10)'], .05)
        self.assertIsNone(proc)
        self.assertIn('recorded_at', capture_hardware())

    def test_warehouse_and_tampering(self):
        pickups, parking = parse_mapd_locations(ROOT / 'data/sample/warehouse.map')
        self.assertEqual((len(pickups), len(parking)), (302, 50))
        for n in [10, 50]:
            r = run_lifelong_json_command('tv3', 'own', 'src/tv3/build/lifelong {instance}',
                'data/sample/warehouse.map', n, 3, 1., 500, 500, 5)
            self.assertTrue(r['validated'])
            self.assertEqual(r['makespan'], 500)
            out = {k: r[k] for k in ['tasks', 'tasks_finished', 'throughput', 'service_time']}
            # Results record rounds display metrics; use precise log-derived values.
            done = [t for t in out['tasks'] if t['finished'] >= 0]
            out['service_time'] = sum(t['finished']-t['release'] for t in done)/len(done)
            traj = [[tuple(p) for p in cfg] for cfg in r['trajectory']]
            validate_task_log(out, traj, n, 500, 500, 1., pickups)
            for field, value in [('throughput', 999), ('tasks_finished', -1)]:
                bad = copy.deepcopy(out); bad[field] = value
                with self.assertRaises(ValueError):
                    validate_task_log(bad, traj, n, 500, 500, 1., pickups)
            bad = copy.deepcopy(out); bad['tasks'][0]['release'] = 999
            with self.assertRaises(ValueError):
                validate_task_log(bad, traj, n, 500, 500, 1., pickups)
            with self.assertRaises(ValueError):
                validate_task_log(out, traj[:1], n, 500, 500, 1., pickups)


if __name__ == '__main__':
    unittest.main()
