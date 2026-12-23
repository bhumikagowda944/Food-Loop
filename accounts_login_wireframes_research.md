 Amulya A – Accounts Module (Sprint 1)

 Task 1: Login, logout, forgot password

**Done when:** Django's auth views work with our templates. Login is by email. The reset email shows in the console in dev. After login, the user lands on a placeholder page per role. There are tests for login with a wrong password.

### Research findings

1. Use Django's built-in auth views, not custom ones**
Django already ships `LoginView`, `LogoutView`, `PasswordResetView`, `PasswordResetDoneView`, `PasswordResetConfirmView` and `PasswordResetCompleteView`. Add them with one line in the root `urls.py`:

```python
path("accounts/", include("django.contrib.auth.urls"))
```

We only write the templates, in `templates/registration/`:
- `login.html`
- `password_reset_form.html`
- `password_reset_done.html`
- `password_reset_confirm.html`
- `password_reset_complete.html`
- `password_reset_email.html` (email body)

**2. Login by email**
Django logs in by username by default. Because our `AUTH_USER_MODEL` is set before the first migrate (Roles task), we have two options:
- Set `USERNAME_FIELD = "email"` on the custom user model. This is the simplest and recommended approach.
- Or write a custom auth backend that looks the user up by email.

We will use `USERNAME_FIELD = "email"`, with a custom `UserManager` whose `create_user` and `create_superuser` take the email. The login form label then shows "Email".

**3. Logout**
Since Django 5.0, `LogoutView` accepts **POST only**. So the logout button must be a small form with `{% csrf_token %}` and a submit button, not a plain link. Set `LOGOUT_REDIRECT_URL = "login"`.

**4. Forgot password flow (4 steps)**
1. The user enters their email (`password_reset`).
2. Django shows "email sent" (`password_reset_done`).
3. The user clicks the link in the email (`password_reset_confirm`) and sets a new password.
4. Django shows "done" (`password_reset_complete`).

Django does not reveal whether an email exists. This is good for security, and we keep it that way.

**5. Email in dev: show in console**
In `settings.py`:

```python
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```

The reset link then prints in the terminal where `runserver` is running. In production we switch to SMTP.

**6. Redirect to a placeholder page per role after login**
1.Set `LOGIN_REDIRECT_URL = "role_redirect"`.
 2.Make one `role_redirect` view that checks `user.has_role(...)` (the helper from the Roles task) and redirects to one of these placeholder pages: `food_business`, `event_donor`, `receiver`, `volunteer`, `admin`.
3.If a user has many roles, use a fixed priority order (e.g. admin → food_business → event_donor → volunteer → receiver). Decide this with the team.
4. Protect the placeholder pages with `@login_required`.

**7. Tests to write (`accounts/tests.py`)**
1.Login works with the correct email and password and redirects to the role page.
2. Login with a **wrong password** fails and shows an error (required in the sheet).
3. Login with an unknown email fails.
4. Logout (POST) ends the session.
5.The reset email is sent (check `mail.outbox`) and contains the reset link.
6. Anonymous users are redirected from the role pages to login.

### Steps
1.[ ] Confirm the custom user model has `USERNAME_FIELD = "email"`
-2[ ] Add auth URLs and settings (`LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`, `EMAIL_BACKEND`)
-3.[ ] Create the 6 templates
4.[ ] Create the `role_redirect` view and 5 placeholder pages
5.[ ] Write the tests
6.[ ] Update the status and PR link in the sheet



## Task 2: Wireframes – account pages

**Done when:** Paper or Figma, one image per page, saved in `docs/wireframes/accounts/`. Mobile size first.

### Pages to draw
1. Register
2. Email code (verification)
3. Login
4. Forgot password
5. Upload documents
6. Waiting for approval
7. Profile

### Research findings
- **Mobile first:** design at about 360×800 px (a common Android size), then adapt for desktop.
- **Tools:** Figma is free and lets us export PNG. Pen and paper also works if we photograph it clearly.
- **File names:** use clear, ordered names, e.g. `01-register.png`, `02-email-code.png`, `03-login.png`, `04-forgot-password.png`, `05-upload-documents.png`, `06-waiting-approval.png`, `07-profile.png`.

### What each page should show
Page                                                             Main elements 
Register                                      Name, email, phone, password, role choice, organization details, Register button, "Already have an account? Login" 
Email code                                    Message "We sent a code to your email", code input, Verify, Resend code 
Login                                         Email, password, Login button, "Forgot password?", link to Register 
Forgot password                               Email input, Send reset link, Back to login 
Upload documents                              Document type, file picker with preview, License number, Submit 
Waiting for approval                          Status message, what happens next, Logout 
Profile                                       Name, email, phone, roles, organization, status, Edit 

### Design tips
1.One main action per screen with a big, thumb-friendly button.
2.Show error messages under the field they belong to.
3.Use the same layout, colors and button style on every page.

### Steps
1.[ ] Sketch all 7 pages on mobile size
2.[ ] Export or photograph one image per page
3. [ ] Save in `docs/wireframes/accounts/`
4.[ ] Update the status and PR link in the sheet
- [ ] Export or photograph one image per page
- [ ] Save in `docs/wireframes/accounts/`
- [ ] Update the status and PR link in the sheet
