# Writing good tests

## What a good test is

A test checks behavior through a public interface. The code behind it can change completely and the test still passes. A good test name reads like a requirement: `user can check out with a valid cart`.

## Seams

A **seam** is the public boundary a test drives. Tests live at the seams listed in `spec.md`. Add a seam only after the user agrees to it.

## Expected values

Expected values come from a source independent of the code: a literal, a worked example, the spec.

```python
# Bad: recomputes the answer the way the code does, so it can never fail
assert total(items) == sum(i.price for i in items)

# Good: a known literal
assert total([Item(10), Item(5)]) == 15
```

## Verify through the interface

```python
# Bad: reaches past the interface into storage
create_user("Alice")
assert db.query("SELECT * FROM users WHERE name = 'Alice'")

# Good: reads back through the same interface
user = create_user("Alice")
assert get_user(user.id).name == "Alice"
```

## Mocks

Mock only what you do not own or cannot run in a test: network services, clocks, hardware, paid APIs. Never mock a module of this project to test another module of this project. If a test needs that, the seam is in the wrong place.

## Signs a test is wrong

- It breaks on a refactor that kept behavior the same.
- It asserts call counts or call order on internal functions.
- It tests a private function.
- Its name describes how the code works, not what it does.
- It passed before the code it tests existed.

## Test comments

Tests may carry longer comments and docstrings. Use them to walk through setup, action, and the reason for the expected value.
