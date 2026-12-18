---
name: severin-principle-simplicity
description: "Use when a Python class, wrapper or extension point adds steps without solving a current problem."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Make each abstraction earn its place

## Goal

Remove steps a Python reader must follow without moving their complexity
to callers. Preserve behavior and supported public contracts.

## Scope

Decide whether to keep an abstraction. Leave the design of its interface
to the deep modules principle and its branches to control flow.

## Decision rules

1. Follow a real call from input to result. For each layer, name what
   callers would have to do themselves if you removed it.
2. Keep a layer that protects an invariant, owns a resource or hides
   a decision that would otherwise spread across callers.
3. If an object only carries arguments to a single call, try a function.
   If a wrapper only forwards arguments, try calling its target directly.
4. Compare the call sites. Keep the simpler version only if it preserves
   the contract without duplicating setup or policy.

## Avoid: a disposable object holds one argument

```python
from decimal import Decimal


class PriceCalculator:
    def __init__(self, tax_rate: Decimal):
        self.tax_rate = tax_rate

    def calculate(self, net: Decimal) -> Decimal:
        return net * (1 + self.tax_rate)


gross = PriceCalculator(Decimal("0.23")).calculate(Decimal("100"))
```

## Prefer: name the operation and pass both inputs

```python
from decimal import Decimal


def gross_price(net: Decimal, *, tax_rate: Decimal) -> Decimal:
    return net * (1 + tax_rate)


gross = gross_price(Decimal("100"), tax_rate=Decimal("0.23"))
```

The example keeps the existing decimal arithmetic. Rounding policy
belongs to the pricing contract, not this refactor.

## Gotchas

One method alone does not make a class redundant. A caller may reuse a
configured instance across a batch or rely on its interface. Search
exports and external consumers before deleting a public name.

## Verify

Compare the old and new results for zero, fractional and ordinary inputs.
Check failure behavior too. Inspect every changed caller for repeated
configuration. If the shorter version spreads the tax rule, keep the
abstraction.
