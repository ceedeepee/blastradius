def base_price(sku):
    return 10
def apply_tax(x):
    return x * 1.1
def quote(sku):
    return apply_tax(base_price(sku))
def legacy_discount(x):
    return x * 0.9
