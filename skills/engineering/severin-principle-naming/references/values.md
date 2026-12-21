# Naming values

Read the expression where the value influences a decision. A name earns
its qualifiers if removing them makes two different values look alike.

## Name the role

Keep the type fixed. What could the reader accidentally swap?

```python
# Avoid
def transfer(user1: User, user2: User) -> None: ...
def book(date1: date, date2: date) -> None: ...


# Prefer
def transfer(sender: User, recipient: User) -> None: ...
def book(check_in_date: date, check_out_date: date) -> None: ...
```

Check the actual direction of the transfer before assigning roles.
Preserve existing keyword names in public signatures.

## Name collections by their contents

```python
# Avoid when the selection matters
users: list[User]
orders: list[Order]
invoices: list[Invoice]

# Prefer when the producer guarantees each restriction
inactive_users: list[User]
unfulfilled_orders: list[Order]
overdue_invoices: list[Invoice]
```

Use `users` for all users. Use `user` for one member. Avoid `users_list`
when the annotation already says `list`. If a map's key matters, use
`users_by_id`. It tells the caller how to look up a user.

## Match name length to scope

Read the most distant use without scrolling to the definition. Add
the missing context there, not a minimum number of characters.

```python
# Avoid
for current_iteration_index in range(10):
    print(current_iteration_index)

# Prefer
for i in range(10):
    print(i)
```

A short loop does not justify `u` when `user` explains the value.
For nested loops use the roles, such as `row` and `column`, when
the difference controls which cell changes.

```python
def calculate_total(items: list[Item]) -> Decimal:
    subtotal = sum(item.price for item in items)
    tax = subtotal * TAX_RATE
    return subtotal + tax
```

The function supplies the context for `subtotal` and `tax`. A constant
imported into another module needs to carry more of that context:

```python
DEFAULT_PAYMENT_TIMEOUT_SECONDS = 30
MAX_CONCURRENT_DOWNLOADS = 10
```

### Use established abbreviations

Prefer `user_id`, `api_url` and `http_status` to spelling out familiar
terms. Expand private shorthand like `usr` and `txn` unless the domain
uses those exact terms. A reader should not have to guess whether
`dt` means a date, an instant or an elapsed interval.

### Preserve mathematical notation

```python
def quadratic_roots(a: float, b: float, c: float): ...
```

For the coefficients of `ax² + bx + c`, the letters let the reader
compare code with the formula directly. Outside that formula, name
the quantity rather than reusing its letter.

## Keep meaningful units

An `int` does not distinguish seconds from milliseconds. Confirm the
unit in a producer, external schema, calculation or consuming API.
A magnitude such as `5000` does not prove anything by itself.

```python
# Avoid
timeout = 5000
distance = 120
discount = 20
price = 1500

# Prefer after confirming the units
timeout_ms = 5000
distance_km = 120
discount_percent = 20
price_cents = 1500
```

If a type already carries the meaning, drop the redundant suffix:

```python
timeout = timedelta(seconds=5)
```

This illustrates a different representation. A rename alone must not
convert a number, rescale a discount or introduce a new type. Preserve
currency information when callers handle more than one currency.

## Distinguish time semantics

| Name | Type | Meaning |
| --- | --- | --- |
| `created_at` | `datetime` | Creation instant |
| `expires_at` | `datetime` | Expiration instant |
| `due_date` | `date` | Calendar date a payment is due |
| `duration` | `timedelta` | Elapsed time |
| `duration_ms` | `int` | Elapsed milliseconds |
| `retry_count` | `int` | Number of retries |
| `retry_interval` | `timedelta` | Delay between retries |

Check the arithmetic. Subtracting two instants produces a duration.
Adding a duration to an instant produces another instant. Verify whether
the count includes the first attempt before choosing `retry_count` or
`attempt_count`. A suffix such as `_at` does not establish a time zone.

## Remove context already supplied by the owner

Read imports, the receiver and the member together:

```python
# Avoid
from users.user_repository import UserRepository

user_repository = UserRepository()
user = user_repository.get_user_by_user_id(user_id)
```

```python
# Prefer if the package exports the class and lookup can return None
from users import UserRepository

users = UserRepository()
user = users.find(user_id)
```

Keep `find_by_email` if the receiver also supports other lookup keys.
Do not invent an export or change missing-result behavior to shorten a call.

```python
# Avoid
class Invoice:
    invoice_id: InvoiceId
    invoice_number: str
    invoice_status: InvoiceStatus
    invoice_total: Decimal


# Prefer
class Invoice:
    id: InvoiceId
    number: str
    status: InvoiceStatus
    total: Decimal
```

```python
# Avoid
class OrderStatus(Enum):
    ORDER_PENDING = auto()
    ORDER_CANCELLED = auto()


# Prefer
class OrderStatus(Enum):
    PENDING = auto()
    CANCELLED = auto()
```

Compare `OrderStatus.ORDER_PENDING` with `OrderStatus.PENDING`.
If a database stores the member's `.name`, the shorter spelling changes
persisted data. Keep the compatible name and report the migration cost.

## Sources

These Python examples adapt the following discussions:

- Kate Gregory: [parameters](https://youtu.be/aiy5TrU-Hwc?t=1621),
  [scope](https://youtu.be/aiy5TrU-Hwc?t=2358),
  [roles](https://youtu.be/aiy5TrU-Hwc?t=2479) and
  [shortcuts](https://youtu.be/aiy5TrU-Hwc?t=2646).
- CodeAesthetic: [letters](https://youtu.be/-J3wNP6u5YU?t=31),
  [abbreviations](https://youtu.be/-J3wNP6u5YU?t=68),
  [types](https://youtu.be/-J3wNP6u5YU?t=126) and
  [units](https://youtu.be/-J3wNP6u5YU?t=156).
- Convex: [scope](https://youtu.be/FN7hd4FyB5I?t=255),
  [units](https://youtu.be/FN7hd4FyB5I?t=308) and
  [instants versus durations](https://youtu.be/FN7hd4FyB5I?t=407).
- Jack Diederich: [context](https://youtu.be/hZ7hgYKKnF0?t=469).
