# When naming reveals a design problem

## Understand behavior before renaming

Read a caller, the operation and a test that exercises a different path.
Describe what changes for the caller. If the description needs several
verbs, check whether the domain already has a term for the whole action.

## The seven stages of naming

Use Arlo Belshee's stages, presented by Llewellyn Falco, to diagnose
where a name falls short. Start at the first missing insight. Do not
force seven edits or commit a temporary name.

| Stage | What the name reveals | Invoice example |
| --- | --- | --- |
| Missing | A block has no name. | Inline parsing, saving and email |
| Nonsense | A placeholder marks the block. | `process()` |
| Honest | It identifies the subject. | `process_invoice()` |
| Honest & Complete | It exposes the actual work. | `parse_invoice_save_to_database_and_send_email()` |
| Does the Right Thing | The responsibilities fit the operation. | Parse input separately from issuing the invoice. |
| Intent | It describes the caller's goal. | `issue_invoice(invoice)` |
| Domain Abstraction | The receiver supplies the domain concept. | `invoices.issue(invoice)` |

The long name is a diagnostic tool. It exposes a parser, a write and an
email. It does not prove they should live in three separate functions.

If issuing an invoice includes saving it and notifying the customer,
the product may already have this boundary:

```python
invoice = parse_invoice(payload)
issue_invoice(invoice)
```

The signature and the call on an existing domain object might read:

```python
def issue_invoice(invoice: Invoice) -> IssuedInvoice: ...
```

```python
invoices.issue(invoice)
```

These are alternative designs, not equivalent text replacements.
Extracting the parser, changing a return type or introducing a receiver
requires separate approval. If email is optional and surprising, the
shorter name may still hide an effect.

## Move from implementation to intent

Imagine preferences moving from a file to a database and then to a
remote service. Which name stays true at the call site?

| Avoid at the domain boundary | Prefer if this is the actual intent |
| --- | --- |
| `update_config_file()` | `save_preferences()` |
| `fetch_user_from_postgres()` | `find_user()` |
| `send_email_using_sendgrid()` | `send_confirmation_email()` |
| `insert_registration_into_database()` | `register_participant()` |

Confirm each claim. A generic mail transport does not know that a message
confirms anything. A database insert may be only one part of registration.
Keep the technical name when a caller selects that mechanism.

## Detect hidden responsibilities

Consider this module:

```python
# utils.py
def calculate_tax(): ...
def format_currency(): ...
def validate_email(): ...
def generate_invoice_number(): ...
def hash_password(): ...
```

No single business term covers the tax rule and password hashing.
Renaming the file to `common.py` would conceal the same split.
Report the groups the code suggests. An illustrative layout is:

```text
billing/
    taxes.py
    invoices.py
    currency.py
accounts/
    email.py
    passwords.py
```

Do not move these functions as part of a rename. Check who imports
them before proposing new module boundaries.

```python
class PaymentManager:
    def charge(self): ...
    def refund(self): ...
    def generate_report(self): ...
    def send_email(self): ...
```

`PaymentService` still leaves the caller guessing whether email delivery
belongs to payments. Identify what each caller uses. If reporting and
email change independently of charging and refunds, flag the split.

## Recognize vague names

Treat these words as prompts to inspect the contract, not banned tokens:

```text
Manager   Helper    Utils    Processor   Handler   Service   Engine
Common    Misc      Base     Abstract    Data      Info
```

1. Can you describe one responsibility? If not, report the unrelated
   responsibilities and leave the structure intact.
2. Does the name already express that responsibility? If yes, keep it.
   A logging `Handler` may be the exact role a framework expects.
3. Otherwise, name the role and check the new expression at its uses.
   If a class only parses invoices, `InvoiceParser` says what
   `InvoiceProcessor` leaves open.

### Identify redundant namespaces

Read the qualified name, including the package. Compare
`billing.invoices.issue_invoice(invoice)` with `billing.invoices.issue(invoice)`.
Then inspect direct imports. A bare `issue(invoice)` may lose the context
that made the shorter form clear. Preserve the distinction where needed.

## Name scripts by what running them does

Read the command with its usual arguments. Check the default action,
what it acts on and what it changes. Compare these commands:

```text
python preview_order_import.py orders.csv
python import_orders.py orders.csv
```

The first shows proposed changes. The second writes orders. Calling
both scripts `process_orders.py` would hide the difference. Keep a
qualifier if dropping it could make someone run the wrong command.

For new Python files, follow sibling filenames. Use lowercase words
and underscores for importable modules. A command installed separately
can keep its own spelling, such as `import-orders`.

Treat an existing script path as a contract. Check CI, hooks, scheduled
jobs, documentation and callers outside the repository. If only the
separator differs, keep the working command unless the user approves
a migration.

## Distinguish abstractions from implementations

Name a shared contract for what a caller needs, such as `UserRepository`.
Use `PostgresUserRepository` when the caller must select that adapter.
`BaseUserRepository` and `AbstractUserRepository` describe inheritance
but do not say which behavior subclasses share. Inspect the contract
before choosing a replacement. Do not add a base class to fit a name.

## Preserve domain vocabulary

Check these sources in order. Compare what each term refers to, not
just how often it occurs:

1. The target project's `GLOSSARY.md`, if present.
2. Domain models and the transitions they allow.
3. Public APIs and operation names.
4. Tests that describe business behavior.
5. Product documentation, UI labels, reports and team terminology.

If `customer`, `client`, `buyer` and `purchaser` identify the same role,
use the established term, for example `customer`. Keep `buyer` distinct
when one person pays and another receives the service.

```python
# Avoid if all three operations concern bookings
def create_booking(): ...
def cancel_reservation(): ...
def list_appointments(): ...


# Prefer
def create_booking(): ...
def cancel_booking(): ...
def list_bookings(): ...
```

If `Reservation` holds a slot temporarily and `Booking` confirms it,
keep both. If the tests and glossary disagree, show the conflicting
uses, propose a distinction and ask the user before changing those terms.

## Stop before changing architecture

Separate a safe rename from a design proposal. Name the specific effect
or responsibility the candidate would hide. Keep the public interface,
module layout, error policy and execution order intact. If no honest name
fits, report why instead of inventing a broader suffix.

## Sources

The invoice example adapts the stages to Python. The proposed module
layout illustrates the diagnosis, not a prescribed architecture.

- Llewellyn Falco: [seven stages](https://youtu.be/DkcUyfOjr5Y?t=84)
  and [moving toward intent](https://youtu.be/DkcUyfOjr5Y?t=126).
- Kate Gregory: [name drift](https://youtu.be/aiy5TrU-Hwc?t=485),
  [vocabulary](https://youtu.be/aiy5TrU-Hwc?t=863),
  [intent](https://youtu.be/aiy5TrU-Hwc?t=971),
  [classes](https://youtu.be/aiy5TrU-Hwc?t=1749),
  [renaming](https://youtu.be/aiy5TrU-Hwc?t=2886) and
  [design signals](https://youtu.be/aiy5TrU-Hwc?t=3090).
- CodeAesthetic: [interfaces](https://youtu.be/-J3wNP6u5YU?t=217),
  [base classes](https://youtu.be/-J3wNP6u5YU?t=270) and
  [utility modules](https://youtu.be/-J3wNP6u5YU?t=345).
- Jack Diederich: [names in context](https://youtu.be/hZ7hgYKKnF0?t=469).
