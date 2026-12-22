"""Exercise the actual contract with a small deterministic host double."""

import json
from types import SimpleNamespace as NS
import sys
import unittest


class Return:
    def __init__(self, data):
        self.calldata = data


def vote(propose, validate):
    answer = propose()
    if not validate(Return(answer)):
        raise ValueError("disagreement")
    return answer


A, B, C, D = ["0x" + s * 40 for s in "abcd"]
gl = NS(
    Contract=object,
    message=NS(sender_address=A),
    public=NS(view=lambda f: f, write=lambda f: f),
    vm=NS(UserError=ValueError, Return=Return, run_nondet_unsafe=vote),
    nondet=NS(web=NS()),
)
sys.modules["genlayer"] = NS(gl=gl, TreeMap=dict)
import contract as c


def answers(a, b=None):
    it = iter([a, a if b is None else b])
    gl.nondet.exec_prompt = lambda *args, **kwargs: next(it)


class ContractTests(unittest.TestCase):
    def setUp(self):
        gl.message.sender_address = A
        self.app = c.LiftTrace()
        self.notes = json.dumps(
            ["Take two pallets from 0 to 5", "One pallet from 1 to 3"]
        )

    def start(self, jobs):
        answers({"jobs": jobs})
        return self.app.plan("X", self.notes, 3, 0, B)

    def test_full_route(self):
        key = self.start([[0, 5, 2], [1, 3, 1]])
        v = json.loads(self.app.trip(key))
        self.assertEqual(v["distance"], 5)
        with self.assertRaises(ValueError):
            self.app.acknowledge(key, 0, 0, 2)
        gl.message.sender_address = B
        for i, (_, _, floor, load) in enumerate(v["events"]):
            state = self.app.acknowledge(key, i, floor, load)
            with self.assertRaises(ValueError):
                self.app.acknowledge(key, i, floor, load)
        self.assertEqual(state, "COMPLETE")

    def test_capacity_detour(self):
        self.assertEqual(c.shortest([[0, 5, 2], [1, 3, 1]], 2, 0)["distance"], 11)

    def test_ambiguous(self):
        self.assertEqual(
            json.loads(self.app.trip(self.start([None, [1, 3, 1]])))["state"],
            "AMBIGUOUS",
        )

    def test_oversize(self):
        self.assertEqual(
            json.loads(self.app.trip(self.start([[0, 5, 4], [1, 3, 1]])))["oversize"],
            [0],
        )

    def test_disagreement(self):
        answers({"jobs": [[0, 5, 2], [1, 3, 1]]}, {"jobs": [[0, 4, 2], [1, 3, 1]]})
        with self.assertRaises(ValueError):
            self.app.plan("X", self.notes, 3, 0, B)
        self.assertEqual(self.app.trip(A + "/X"), "")

    def test_invalid_job(self):
        for row in [[0, 0, 1], [0, 3, True], [1, 2, 0], [0, 41, 1]]:
            with self.assertRaises(ValueError):
                c.manifest({"jobs": [row]}, 1)
