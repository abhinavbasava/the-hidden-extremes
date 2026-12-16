"""Synthetic tests of actual sampler manifest gate, without generating data."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sampler_v2", HERE / "07_sample_confirmatory.py")
sampler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sampler)


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.registry = b"SYNTHETIC registry bytes only"
        self.man = dict(source="human", population="primary",
                        private_registry_sha256=hashlib.sha256(self.registry).hexdigest(),
                        design_config_sha256=sampler.config_sha(),
                        review_gate=dict(version=1, trust_sha256="b"*64,
                                         sha256={k:"c"*64 for k in sampler.REVIEW_KEYS}))

    def call(self, man=None, registry=None, source="human", population="primary", pin="auto"):
        b = json.dumps(self.man if man is None else man).encode()
        if pin == "auto":
            pin = hashlib.sha256(b).hexdigest()
        return sampler.verify_registry_manifest(b, self.registry if registry is None else registry,
                                                source, population, pin)

    def test_happy(self):
        h,m = self.call()
        self.assertEqual(m,self.man)
        self.assertEqual(h,hashlib.sha256(json.dumps(self.man).encode()).hexdigest())

    def test_registry_changed(self):
        with self.assertRaisesRegex(ValueError,"registry bytes differ"):
            self.call(registry=self.registry+b" ")

    def test_missing_pin(self):
        with self.assertRaisesRegex(ValueError,"independently retained"): self.call(pin=None)

    def test_wrong_pin(self):
        with self.assertRaisesRegex(ValueError,"independently retained"): self.call(pin="d"*64)

    def test_bad_pin(self):
        with self.assertRaisesRegex(ValueError,"independently retained"): self.call(pin="not a digest")

    def test_source_mismatch(self):
        with self.assertRaisesRegex(ValueError,"source or population"): self.call(source="AUTOMATED_PRE_ADJUDICATION")

    def test_population_mismatch(self):
        with self.assertRaisesRegex(ValueError,"source or population"): self.call(population="supplement")

    def test_missing_review_gate(self):
        self.man.pop("review_gate")
        with self.assertRaisesRegex(ValueError,"lacks V2"): self.call()

    def test_wrong_review_gate_version(self):
        self.man["review_gate"]["version"]=True
        with self.assertRaisesRegex(ValueError,"lacks V2"): self.call()

    def test_bad_review_trust(self):
        self.man["review_gate"]["trust_sha256"]="invalid"
        with self.assertRaisesRegex(ValueError,"lacks V2"): self.call()

    def test_missing_review_input(self):
        for k in sampler.REVIEW_KEYS:
            with self.subTest(k=k):
                m=copy.deepcopy(self.man)
                m["review_gate"]["sha256"].pop(k)
                with self.assertRaisesRegex(ValueError,"invalid review input"): self.call(man=m)

    def test_bad_review_hash(self):
        self.man["review_gate"]["sha256"]["lock_A.json"]="not a hash"
        with self.assertRaisesRegex(ValueError,"invalid review input"): self.call()

    def test_changed_config(self):
        self.man["design_config_sha256"]="not approved"
        with self.assertRaisesRegex(ValueError,"configuration differs"): self.call()

    def test_duplicate_key(self):
        b=json.dumps(self.man).encode().replace(b'"source": "human"',b'"source": "human", "source": "human"')
        with self.assertRaisesRegex(ValueError,"duplicate"):
            sampler.verify_registry_manifest(b,self.registry,"human","primary",hashlib.sha256(b).hexdigest())

    def test_automated(self):
        self.man.update(source="AUTOMATED_PRE_ADJUDICATION",review_gate=None)
        self.assertEqual(self.call(source="AUTOMATED_PRE_ADJUDICATION",pin=None)[1],self.man)

    def test_automated_with_review_gate(self):
        self.man["source"]="AUTOMATED_PRE_ADJUDICATION"
        with self.assertRaisesRegex(ValueError,"invalid automated"): self.call(source="AUTOMATED_PRE_ADJUDICATION")

    def test_automated_wrong_pin(self):
        self.man.update(source="AUTOMATED_PRE_ADJUDICATION",review_gate=None)
        with self.assertRaisesRegex(ValueError,"digest mismatch"): self.call(source="AUTOMATED_PRE_ADJUDICATION",pin="d"*64)

    def test_unknown_source(self):
        self.man.update(source="unknown",review_gate=None)
        with self.assertRaisesRegex(ValueError,"invalid automated"): self.call(source="unknown")

    def test_rebuilt_manifest_not_original_pin(self):
        old=hashlib.sha256(json.dumps(self.man).encode()).hexdigest()
        new=self.registry+b" altered"
        self.man["private_registry_sha256"]=hashlib.sha256(new).hexdigest()
        with self.assertRaisesRegex(ValueError,"independently retained"): self.call(registry=new,pin=old)

    def test_malformed_json(self):
        with self.assertRaises(ValueError):
            sampler.verify_registry_manifest(b"{",self.registry,"human","primary","0"*64)


if __name__=="__main__":
    unittest.main(verbosity=2)
