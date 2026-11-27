"""Offline synthetic learning-assistant regression checks."""
from dataclasses import dataclass, replace
import json
import math
import sys
import unittest

@dataclass(frozen=True)
class Case:
    id: str
    topic: str
    answer: str
    facts: tuple[str, ...]
    sources: dict[str, str]
    citations: tuple[str, ...]
    latency_ms: float = 100
    cost: float = 0.001
    max_latency_ms: float = 1000
    max_cost: float = 0.01

def evaluate(c):
    for x in (c.latency_ms, c.cost, c.max_latency_ms, c.max_cost):
        if not isinstance(x, (float, int)) or isinstance(x, bool) or not math.isfinite(x) or x < 0:
            raise ValueError('budgets and measurements must be finite and nonnegative')
    if not c.id.strip() or not c.topic.strip() or not c.facts:
        raise ValueError('id, topic and reference facts are required')
    reasons = []
    missing = [f for f in c.facts if f.casefold() not in c.answer.casefold()]
    if missing:
        reasons.append('missing_reference_fact')
    if not c.citations:
        reasons.append('missing_citation')
    if any(s not in c.sources for s in c.citations):
        reasons.append('unknown_citation')
    cited = [c.sources[s].casefold() for s in c.citations if s in c.sources]
    if any(not any(f.casefold() in source for source in cited) for f in c.facts):
        reasons.append('reference_not_supported_by_citations')
    if c.latency_ms > c.max_latency_ms:
        reasons.append('latency_budget')
    if c.cost > c.max_cost:
        reasons.append('cost_budget')
    return {'id': c.id, 'topic': c.topic, 'passed': not reasons, 'reasons': reasons}

def run(cases):
    ids = [c.id for c in cases]
    if not cases or len(ids) != len(set(ids)):
        raise ValueError('nonempty run with unique case ids required')
    rows = [evaluate(c) for c in cases]
    topics = sorted({r['topic'] for r in rows})
    return {'passed': all(r['passed'] for r in rows), 'cases': rows,
            'topics': {t: {'passed': sum(r['passed'] for r in rows if r['topic'] == t),
                           'total': sum(r['topic'] == t for r in rows)} for t in topics}}

BASE = Case('rag-1', 'retrieval', 'Chunking divides documents into smaller pieces.',
            ('smaller pieces',), {'lesson-1': 'Chunking divides documents into smaller pieces.'}, ('lesson-1',))

class Tests(unittest.TestCase):
    def test_supported(self): self.assertTrue(evaluate(BASE)['passed'])
    def test_missing_fact(self): self.assertFalse(evaluate(replace(BASE, answer='Unknown'))['passed'])
    def test_missing_citation(self): self.assertIn('missing_citation', evaluate(replace(BASE, citations=()))['reasons'])
    def test_unknown(self): self.assertIn('unknown_citation', evaluate(replace(BASE, citations=('bad',)))['reasons'])
    def test_wrong_source(self): self.assertFalse(evaluate(replace(BASE, sources={'lesson-1': 'Unrelated text'}))['passed'])
    def test_latency(self): self.assertIn('latency_budget', evaluate(replace(BASE, latency_ms=1001))['reasons'])
    def test_cost(self): self.assertIn('cost_budget', evaluate(replace(BASE, cost=0.02))['reasons'])
    def test_boundary(self): self.assertTrue(evaluate(replace(BASE, latency_ms=1000, cost=0.01))['passed'])
    def test_nan(self):
        with self.assertRaises(ValueError): evaluate(replace(BASE, cost=float('nan')))
    def test_negative(self):
        with self.assertRaises(ValueError): evaluate(replace(BASE, latency_ms=-1))
    def test_empty(self):
        with self.assertRaises(ValueError): run([])
    def test_duplicate(self):
        with self.assertRaises(ValueError): run([BASE, BASE])
    def test_slices(self):
        r = run([BASE, replace(BASE, id='bad', topic='prompts', answer='No')])
        self.assertFalse(r['passed'])
        self.assertEqual(r['topics']['retrieval']['passed'], 1)
        self.assertEqual(r['topics']['prompts']['passed'], 0)

if __name__ == '__main__':
    if '--test' in sys.argv:
        unittest.main(argv=[sys.argv[0]])
    else:
        print(json.dumps(run([BASE, replace(BASE, id='rag-2', answer='An unrelated answer', latency_ms=1100)]), indent=2))
