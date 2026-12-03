from pathlib import Path
from blastradius.core import Graph, main
S = Path(__file__).parent.parent / "sample"

def g():
    x = Graph(); x.ingest(S); return x

def test_impacted_tests_transitive():
    assert g().impacted_tests("app.pricing.base_price") == ["tests.test_cart.test_total"]

def test_impacted_modules():
    assert g().impacted_modules("app.pricing") == ["app.cart", "tests.test_cart"]

def test_untested():
    assert g().untested() == ["app.pricing.legacy_discount"]

def test_cli(capsys):
    assert main([str(S), "untested"]) == 0
    assert "legacy_discount" in capsys.readouterr().out
