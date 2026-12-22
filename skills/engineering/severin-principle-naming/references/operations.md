# Naming operations

Read the call as a claim about what the caller gets and what can change.
Check the return annotation, then trace a hit, a miss and a failure.
The verbs below are Python defaults, not a requirement to change behavior.

## Choose verbs by contract

### Reading data

| Verb | What the caller can expect | Example |
| --- | --- | --- |
| `find_` | One match or `None` | `find_user(user_id)` |
| `require_` | One match or an exception on absence | `require_user(user_id)` |
| `list_` | A materialized collection, possibly empty | `list_active_users()` |
| `iter_` | An iterator over results | `iter_transactions()` |
| `fetch_` | Retrieval from an external source | `fetch_exchange_rates()` |
| `load_` | Read a representation into memory | `load_preferences()` |

`fetch_` and `load_` describe the source or work, not the missing case.
If callers need to distinguish absence, prefer the verb for that contract.
Check local usage before assigning a meaning to `get_`. Python's
`dictionary.get("missing")` can return `None`. Other APIs raise on a miss.

```python
def find_user(user_id: UserId) -> User | None: ...
def require_user(user_id: UserId) -> User: ...
def list_active_users() -> list[User]: ...
def iter_transactions() -> Iterator[Transaction]: ...
def fetch_exchange_rates() -> ExchangeRates: ...
```

An exception on absence must already be part of the implementation.
Do not add one to justify `require_`. Keep a distinct domain outcome
if the operation already returns one.

### Transforming data

| Verb | Operation | Example |
| --- | --- | --- |
| `parse_` | Interpret input as a structure | `parse_invoice(raw)` |
| `format_` | Produce a display representation | `format_currency(amount)` |
| `calculate_` | Compute a value | `calculate_tax(amount)` |
| `normalize_` | Convert to a canonical form | `normalize_email(email)` |
| `serialize_` | Encode an object for storage or transport | `serialize_order(order)` |
| `build_` | Assemble an object from parts | `build_report(rows)` |

```python
def parse_invoice(raw: str) -> Invoice: ...
def format_currency(amount: Decimal) -> str: ...
def calculate_tax(amount: Decimal) -> Decimal: ...
def normalize_email(email: str) -> str: ...
```

Two functions may return `str` yet serve different readers. A receipt
needs `format_currency`. A payment API needs the representation its
protocol specifies, not a localized display string.

### Changing state and triggering effects

Name the transition the caller requests. Use `create_account`,
`update_profile` and `delete_project` for those operations. Prefer
`cancel_subscription` over `update_subscription` when cancellation
is the only supported transition.

Check what has happened when the function returns:

```python
# Avoid: the worker, not this function, attempts delivery.
def send_notification(message: Message) -> JobId:
    return queue.enqueue(message)


# Prefer
def enqueue_notification(message: Message) -> JobId:
    return queue.enqueue(message)
```

Use `send_notification` or `send_confirmation` for the sending attempt.
A provider accepting a request does not prove that the recipient read it.

## Distinguish queries from commands

```python
# Avoid
def get_user(user_id: UserId) -> User:
    user = db.find_user(user_id)
    if user is None:
        user = db.create_user(user_id)
    return user


# Prefer
def get_or_create_user(user_id: UserId) -> User:
    user = db.find_user(user_id)
    if user is None:
        user = db.create_user(user_id)
    return user
```

At the call site, `users.get_or_create(user_id)` keeps the write visible.
The name does not promise atomicity. A rename cannot prevent a race.

```python
# Avoid
def validate_order(order: Order) -> None:
    validate_items(order)
    reserve_inventory(order)
    charge_customer(order)


# Prefer if these steps constitute placing the order in this product
def place_order(order: Order) -> None:
    validate_items(order)
    reserve_inventory(order)
    charge_customer(order)
```

Would a caller run this function twice to check two versions of an order?
`validate_order` invites that mistake. If placing an order normally
defers payment, `place_order` still hides the charge. Name that effect.

## Name predicates

| Meaning | Prefer | Read it in context |
| --- | --- | --- |
| State | `is_` | `if user.is_active:` |
| Possession | `has_` | `if user.has_subscription:` |
| Capability or permission | `can_` | `if can_publish(user, article):` |
| Decision | `should_` | `if should_retry(response):` |

`can_retry` asks if retrying is possible. `should_retry` asks whether
the policy recommends it. Neither name promises to perform the retry.

```python
# Avoid
if not user.is_not_verified:
    send_receipt()

# Prefer when the two predicates are exact complements
if user.is_verified:
    send_receipt()
```

Verify the positive and negative cases, including unknown states.
Do not just rename the field and remove `not`. Its producer must already
supply the opposite truth value. Keep direct domain states such as
`is_expired`, `is_blocked` and `is_cancelled`.

## Distinguish validation contracts

```python
def is_valid_email(email: str) -> bool: ...
def validate_email(email: str) -> Email | InvalidEmail: ...
def require_valid_email(email: str) -> Email: ...
```

These are three different operations. The first answers a question.
The second returns either the value or a reason for rejection.
The third raises on invalid input. Check existing callers for a boolean
test, a match on the result or an exception handler.

## Preserve natural counterparts

Given one name, can a reader predict the other? Check that both refer
to the same object and lifecycle before treating them as a pair.

| Avoid | Prefer |
| --- | --- |
| `start` / `finish_process` | `start` / `stop` |
| `open` / `release` | `open` / `close` |
| `first` / `end` | `first` / `last` |
| `next` / `back` | `next` / `previous` |
| `min_price` / `maximum_price` | `min_price` / `max_price` |
| `serialize` / `decode` | `serialize` / `deserialize` |
| `enable` / `turn_off` | `enable` / `disable` |

Keep `end` for an exclusive boundary. It is not the last element.
Keep `finish` for normal completion if `stop` means cancellation.

```python
# Avoid
min_temperature, temperature_max = temperatures
minimum_pressure, max_pressure = pressures

# Prefer
min_temperature, max_temperature = temperatures
min_pressure, max_pressure = pressures
```

## Sources

The verb tables adapt these talks to Python. In particular, `require_`
is a local recommendation, not a universal meaning of `get_`.

- Convex: [absence](https://youtu.be/FN7hd4FyB5I?t=97),
  [local conventions](https://youtu.be/FN7hd4FyB5I?t=190),
  [booleans](https://youtu.be/FN7hd4FyB5I?t=457),
  [collections](https://youtu.be/FN7hd4FyB5I?t=476) and
  [other verbs](https://youtu.be/FN7hd4FyB5I?t=543).
- Kate Gregory: [predicates](https://youtu.be/aiy5TrU-Hwc?t=1411),
  [natural pairs](https://youtu.be/aiy5TrU-Hwc?t=1140) and
  [matching terms](https://youtu.be/aiy5TrU-Hwc?t=2073).
