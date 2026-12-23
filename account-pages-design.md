# Food-Loop
 
## The main idea: design for a donor with food going stale
 A normal sign-up can wait until tomorrow. Surplus food cannot. So each screen should answer two questions: *What do I do now?* and *How long until I can use Food-Loop?*
 
This is a design proposal based on desk research. It has not been tested with users yet.
 
## What the research says
 
 Finding                                                                                                               What we do                                                                            Source |
Logging in should not depend on memorising or retyping codes without another way, such as paste or autofill           Allow paste; use `autocomplete="one-time-code"` and `current-password`        [W3C WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html) |
Forgot password must not reveal whether an account exists                                                             Always show the same message                                                  [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) |
Reset links or codes should be single-use                                                                             Expire them after use and after a time limit                                  [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) |
Correct input types and autocomplete make mobile forms easier                                                         `type="email"`, `type="tel"`, `autocomplete="new-password"`                   [web.dev](https://web.dev/articles/sign-up-form-best-practices) |
 
## Similar projects
 
[FoodResQ](https://github.com/radhakrishna1210/FoodResQ) and [FoodShare India](https://github.com/nithin04gowda/Foodshare-donation-platform) both describe admin verification before an account is trusted.   
These are other GitHub projects, not proof of what works for users.
 
## Page by page
Page                                    What goes on it                                                                                                States to draw 
 1. Register                         Role cards first (food business, event donor, etc.), then name, email, phone, password with show/hide             Email already used (see privacy note), weak password 
 2. Email code                       One input box (not six), email shown with "Change", resend timer                                                  Wrong code, expired code, resent 
 3. Login                            Email, password, show/hide, "Forgot password?", link to register                                                  Wrong email or password (one shared message), unverified, pending 
 4. Forgot password                  Email, then confirmation, then new password                                                                       Expired link or code, success 
 5. Upload documents                 Checklist that changes by role, camera or file, preview, replace                                                  File too big, wrong type, upload failed, retr 
 6. Waiting for approval             Progress steps, what happens next, edit documents, logout                                                         Pending, rejected with reason, approved 
 7. Profile                          Details, role, status badge, documents, change password, logout                                                   View, edit, saved 
 
**Privacy note:** a "this email is already registered" message on Register also reveals that an account exists. The team should decide whether to show it or send an email instead.
 
## Our own ideas (to test)
 
1. **Role-based document list.** A food business and a one-time event donor are unlikely to have the same papers. Show only what each role needs, and say why.
2. **"Prepare these first" card.** Before upload, list the documents so nobody gets stuck halfway.
3. **Timeline instead of a spinner.**
✔ Account created
✔ Email verified
✔ Documents sent
● Admin review   ← you are here
○ Start donating
 
4. **Fix only what failed.** If one document is rejected, show the reason and ask for that file only.
5. **Save and continue later.** After login, return the user to the step they left.
6. **Honest waiting time.** Show "Usually reviewed within X hours" only after the team agrees on X.
 
## Mobile wireframe rules
 
- Draw at 360 px wide.
- One column, one main button per screen.
- Labels stay above fields.
- Buttons at least 44 px tall.
- Show errors next to the field, in words and not by colour alone.
 
## Quick user test
 
Ask 3 to 5 people to register on the paper wireframes. Note where they stop, what they ask, and whether they understand the waiting screen.
 
## Files to add
docs/wireframes/accounts/
  01-register.png
  02-email-code.png
  03-login.png
  04-forgot-password.png
  05-upload-documents.png
  06-waiting-approval.png
  07-profile.png

 
