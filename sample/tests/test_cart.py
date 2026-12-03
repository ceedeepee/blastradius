from app.cart import total
def test_total():
    assert total(["a"]) > 0
