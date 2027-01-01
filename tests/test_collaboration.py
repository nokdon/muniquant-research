"""Exercise the SQLite board with real readers, serialised writers and a restart."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from mfs.collaboration import Board
from mfs.collaboration.access import S12_PROFILE, review_team, ACCESS_PROFILE


A, OTHER, B = "a-astra-free1", "a-opus-free1", "b-astra-hidden"


class Collaboration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name).resolve()
        self.board = Board(self.directory)

    def test_opening_before_reading_any_peer_evidence(self):
        board = self.board
        board.opening(A, "Hypothesis one")
        post = board.post(A, "Early result", snapshot="version one")
        alert = board.post("controller", "Deadline", kind="deadline")
        self.assertEqual([r["id"] for r in board.read(OTHER)], [alert])
        with self.assertRaises(PermissionError):
            board.get(OTHER, post)
        board.opening(OTHER, "Hypothesis two")
        self.assertEqual(board.get(OTHER, post), "version one")
        with self.assertRaises(ValueError):
            board.opening(OTHER, "Rewrite")

    def test_team_boundary_merge_and_recovery(self):
        board = self.board
        for role in (A, B, OTHER):
            board.opening(role, "Initial view")
        research = board.post(A, "Public to my team", kind="proposal", snapshot="evidence")
        private = board.post(A, "For one reviewer", to=OTHER, snapshot="private")
        self.assertEqual(board.get(OTHER, research), "evidence")
        self.assertNotIn(research, board.alerts(B))
        with self.assertRaises(LookupError):
            board.get(B, research)
        with self.assertRaises(PermissionError):
            board.post(A, "Cross-team message", to=B)
        self.assertIsNone(board.merge_if_due(1199.9))
        self.assertFalse(board.merged())
        notice = board.merge_if_due(1200)
        self.assertIsNotNone(notice)
        restarted = Board(self.directory)
        self.assertTrue(restarted.merged())
        self.assertEqual(restarted.merge_if_due(1300), notice)
        self.assertEqual(sum(m["id"] == notice for m in restarted.read(B)), 1)
        self.assertIn(research, restarted.alerts(B))
        self.assertEqual(restarted.get(B, research), "evidence")
        self.assertEqual(restarted.get(OTHER, private), "private")
        with self.assertRaises(LookupError):
            restarted.get(B, private)
        self.assertEqual(review_team(ACCESS_PROFILE, "A"), "B")

    def test_support_sees_contact_but_no_research_body(self):
        self.board.opening(A, "Price pattern")
        msg = self.board.post(A, "hidden research text", to="field", kind="request")
        contact = next(m for m in self.board.read("field") if m["id"] == msg)
        self.assertNotIn("hidden research text", contact["text"])
        self.assertIsNone(contact["digest"])
        with self.assertRaises(PermissionError):
            self.board.post(A, "Request", to="field", kind="request", snapshot="attachment")
        self.board.merge_if_due(1200)
        self.assertIn("hidden research text", [r["text"] for r in self.board.read("field")])

    def test_concurrent_posts_and_recipient_receipts(self):
        board = self.board
        authors = board.researchers
        self.assertEqual(len(authors), 18)
        with ThreadPoolExecutor(max_workers=8) as pool:
            messages = list(pool.map(lambda name: board.opening(name, "My own idea"), authors))
        self.assertEqual(len(board.openings()), 18)
        self.assertEqual(len(board.read(A)), 9)
        self.assertEqual(len(board.read(B)), 9)
        board.merge_if_due(1200)
        msg = messages[0]
        self.assertEqual(len(board.read(B)), 19)
        stamp = board.ack(B, msg)
        self.assertEqual(Board(self.directory).ack(B, msg), stamp)
        self.assertIn(msg, [r["id"] for r in board.read(OTHER, pending=True)])
        self.assertNotIn(msg, [r["id"] for r in board.read(B, pending=True)])

    def test_replies_remain_private(self):
        for name in (A, B, OTHER):
            self.board.opening(name, "Independent result")
        self.board.merge_if_due(1200)
        public = self.board.post(A, "A finding")
        reply = self.board.reply(B, public, "A counterexample", snapshot="trace")
        self.assertEqual(self.board.get(A, reply), "trace")
        with self.assertRaises(LookupError):
            self.board.get(OTHER, reply)

    def test_three_team_profile(self):
        board = Board(self.directory / "three", profile=S12_PROFILE)
        self.assertEqual(len(board.researchers), 24)
        self.assertEqual(review_team(S12_PROFILE, "C"), "A")
        board.opening(A, "One")
        board.opening("c-opus-free2", "Two")
        self.assertEqual(len(board.read(A)), 1)
        board.merge_if_due(1200)
        self.assertEqual(len(board.read(A)), 3)
