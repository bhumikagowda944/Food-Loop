# FL-006 Review Fix Plan

This is what I am going to do to address the review comments on my pull request. I will push the fixes to the same branch (`Sai-Kumar`), so the pull request updates itself.

## Files I will change

| File | Change |
|---|---|
| `accounts/models.py` | Login works with any letter case, `create_superuser` rejects `is_staff=False` and `is_superuser=False`, restore the header line |
| `accounts/migrations/0002_custom_user.py` | Give old users a small-letter email before the unique rule is applied |
| `accounts/tests.py` | Add the new tests, restore the header line |
| `accounts/admin.py` | Restore the header line |
| `FL-006_22-Dec_User_Model.md` | Correct the lines about `AUTH_USER_MODEL` and the admin page |

## Steps

1. **Get the latest code.** Pull `main` and check for other changes in `accounts`.
2. **Fix the code.**
   - Add `get_by_natural_key()` so the login email is trimmed and lowercased.
   - Add the data migration as the first operation in `0002`.
   - Add the `create_superuser` checks.
3. **Add tests** for:
   - login with a mixed-case email
   - `create_user("")` raising `ValueError`
   - superuser defaults: `is_staff`, `is_superuser` and status `active`
   - rejecting `is_staff=False` and `is_superuser=False`
4. **Fix the note and the PR description.** The description will add: "After migrate, log in to admin with your email. If your superuser had no email, it is now `<your username>@foodloop.local`."
5. **Test the migration** on a temporary database with old-style users, including users with no email and with capital letters. My real `foodloop` database stays as it is.
6. **Run all tests** and try an admin login with capital letters in the email.
7. **Commit, pull from `main`, and push.**
8. **Reply on the pull request and request review again.**

## One extra case

If an old database has two users whose emails differ only in capital letters (for example `Sai@x.com` and `sai@x.com`), lowercasing makes them the same and the migration would still fail. I plan to give the second one a different placeholder email. Please tell me if you want it handled another way.
