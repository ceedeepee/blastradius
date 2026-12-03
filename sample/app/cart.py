from app.pricing import quote
def total(skus):
    return sum(quote(s) for s in skus)
