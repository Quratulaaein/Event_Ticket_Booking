# Test report

Generated on 13 Dec 2026 12:48 UTC. Re-run the commands below to refresh it.

**Summary:** 53 backend tests and 7 frontend tests pass. Backend line coverage is 99% (the demo seed script is excluded).

## Backend (pytest + coverage)

```
cd backend && python -m pytest -o addopts="" -v --cov=app --cov-report=term
```

```text
============================= test session starts ==============================
testpaths: tests
collecting ... collected 53 items

tests/test_auth.py::test_register_creates_a_user_without_exposing_the_password PASSED [  1%]
tests/test_auth.py::test_register_rejects_duplicate_email PASSED         [  3%]
tests/test_auth.py::test_register_rejects_short_password_and_bad_email PASSED [  5%]
tests/test_auth.py::test_configured_admin_email_registers_as_admin PASSED [  7%]
tests/test_auth.py::test_login_returns_a_bearer_token PASSED             [  9%]
tests/test_auth.py::test_login_rejects_wrong_password_and_unknown_user PASSED [ 11%]
tests/test_auth.py::test_protected_endpoint_requires_a_valid_token PASSED [ 13%]
tests/test_bookings.py::test_booking_reduces_seats_and_records_the_booking PASSED [ 15%]
tests/test_bookings.py::test_booking_can_take_the_last_seats PASSED      [ 16%]
tests/test_bookings.py::test_invalid_ticket_counts_are_rejected_and_seats_do_not_change[0] PASSED [ 18%]
tests/test_bookings.py::test_invalid_ticket_counts_are_rejected_and_seats_do_not_change[-2] PASSED [ 20%]
tests/test_bookings.py::test_invalid_ticket_counts_are_rejected_and_seats_do_not_change[1.5] PASSED [ 22%]
tests/test_bookings.py::test_invalid_ticket_counts_are_rejected_and_seats_do_not_change[2] PASSED [ 24%]
tests/test_bookings.py::test_invalid_ticket_counts_are_rejected_and_seats_do_not_change[None] PASSED [ 26%]
tests/test_bookings.py::test_invalid_ticket_counts_are_rejected_and_seats_do_not_change[True] PASSED [ 28%]
tests/test_bookings.py::test_booking_more_tickets_than_available_is_rejected PASSED [ 30%]
tests/test_bookings.py::test_past_events_cannot_be_booked PASSED         [ 32%]
tests/test_bookings.py::test_booking_a_missing_event_returns_404 PASSED  [ 33%]
tests/test_bookings.py::test_booking_price_is_fixed_at_time_of_booking PASSED [ 35%]
tests/test_bookings.py::test_admin_can_add_seats PASSED                  [ 37%]
tests/test_bookings.py::test_only_admins_can_add_seats PASSED            [ 39%]
tests/test_bookings.py::test_add_seats_rejects_invalid_amounts[0] PASSED [ 41%]
tests/test_bookings.py::test_add_seats_rejects_invalid_amounts[-5] PASSED [ 43%]
tests/test_bookings.py::test_add_seats_rejects_invalid_amounts[2.5] PASSED [ 45%]
tests/test_bookings.py::test_my_bookings_lists_only_my_bookings_newest_first PASSED [ 47%]
tests/test_cancellation.py::test_cancelling_marks_booking_cancelled_and_returns_seats PASSED [ 49%]
tests/test_cancellation.py::test_a_booking_cannot_be_cancelled_twice PASSED [ 50%]
tests/test_cancellation.py::test_only_the_user_who_booked_can_cancel PASSED [ 52%]
tests/test_cancellation.py::test_cannot_cancel_after_the_event_has_started PASSED [ 54%]
tests/test_cancellation.py::test_cancelling_a_missing_booking_returns_404 PASSED [ 56%]
tests/test_events.py::test_admin_can_create_an_event PASSED              [ 58%]
tests/test_events.py::test_non_admin_cannot_create_update_or_delete_events PASSED [ 60%]
tests/test_events.py::test_event_code_must_be_unique_on_create PASSED    [ 62%]
tests/test_events.py::test_event_code_must_be_unique_on_update PASSED    [ 64%]
tests/test_events.py::test_event_validation_rejects_bad_values PASSED    [ 66%]
tests/test_events.py::test_admin_can_update_an_event PASSED              [ 67%]
tests/test_events.py::test_updating_or_deleting_a_missing_event_returns_404 PASSED [ 69%]
tests/test_events.py::test_admin_can_delete_an_event PASSED              [ 71%]
tests/test_events.py::test_list_shows_only_upcoming_events_sorted_by_date PASSED [ 73%]
tests/test_health.py::test_health_endpoint_reports_ok PASSED             [ 75%]
tests/test_search.py::test_search_by_name_is_case_insensitive_and_partial PASSED [ 77%]
tests/test_search.py::test_search_by_venue PASSED                        [ 79%]
tests/test_search.py::test_search_by_category PASSED                     [ 81%]
tests/test_search.py::test_search_by_price_range PASSED                  [ 83%]
tests/test_search.py::test_search_by_date_range PASSED                   [ 84%]
tests/test_search.py::test_search_combines_filters PASSED                [ 86%]
tests/test_search.py::test_search_with_no_filters_returns_all_upcoming PASSED [ 88%]
tests/test_search.py::test_search_rejects_an_inverted_price_range PASSED [ 90%]
tests/test_security.py::test_password_hash_round_trip PASSED             [ 92%]
tests/test_security.py::test_same_password_gets_a_different_salt_each_time PASSED [ 94%]
tests/test_security.py::test_malformed_hash_never_verifies PASSED        [ 96%]
tests/test_security.py::test_token_round_trip_and_tampering PASSED       [ 98%]
tests/test_security.py::test_expired_token_is_rejected PASSED            [100%]

================================ tests coverage ================================
_______________ coverage: platform linux, python 3.13.18-final-0 _______________

Name                              Stmts   Miss  Cover
-----------------------------------------------------
app/__init__.py                       0      0   100%
app/clock.py                          3      0   100%
app/config.py                        14      0   100%
app/database.py                       7      0   100%
app/deps.py                          28      0   100%
app/errors.py                        13      0   100%
app/main.py                          34      0   100%
app/models.py                        32      0   100%
app/routers/__init__.py               0      0   100%
app/routers/auth.py                  24      0   100%
app/routers/bookings.py              21      0   100%
app/routers/events.py                25      0   100%
app/schemas.py                       89      1    99%
app/security.py                      31      0   100%
app/services/__init__.py              0      0   100%
app/services/booking_service.py      49      2    96%
app/services/event_service.py        60      2    97%
-----------------------------------------------------
TOTAL                               430      5    99%
============================== 53 passed in 3.96s ==============================
```

## Frontend (Vitest)

```
cd frontend && npm test
```

```text


 ✓ src/lib/rules.test.js (7 tests) 15ms

 Test Files  1 passed (1)
      Tests  7 passed (7)
   Start at  12:48:07
   Duration  275ms (transform 30ms, setup 0ms, collect 22ms, tests 15ms, environment 0ms, prepare 56ms)

```
