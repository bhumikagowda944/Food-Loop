// Login page JS: show/hide password and basic checks before the form is sent.
// The server checks everything again, this is only so the user gets quick feedback.

var form = document.getElementById("login-form");
var emailInput = document.getElementById("id_username");
var passwordInput = document.getElementById("id_password");
var emailError = document.getElementById("email-error");
var passwordError = document.getElementById("password-error");
var showPassword = document.getElementById("show-password");
var loginBtn = document.getElementById("login-btn");

showPassword.addEventListener("change", function () {
  passwordInput.type = showPassword.checked ? "text" : "password";
});

function checkEmail() {
  var value = emailInput.value.trim();
  var pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (value === "") {
    emailError.textContent = "Please enter your email.";
    return false;
  }
  if (!pattern.test(value)) {
    emailError.textContent = "Please enter a valid email.";
    return false;
  }
  emailError.textContent = "";
  return true;
}

function checkPassword() {
  if (passwordInput.value === "") {
    passwordError.textContent = "Please enter your password.";
    return false;
  }
  passwordError.textContent = "";
  return true;
}

emailInput.addEventListener("blur", checkEmail);
passwordInput.addEventListener("blur", checkPassword);

form.addEventListener("submit", function (event) {
  var emailOk = checkEmail();
  var passwordOk = checkPassword();
  if (!emailOk || !passwordOk) {
    event.preventDefault();
    return;
  }
  // stop the user from clicking twice
  loginBtn.disabled = true;
  loginBtn.textContent = "Please wait...";
});

// if the user comes back with the browser back button, enable the button again
window.addEventListener("pageshow", function (event) {
  if (event.persisted) {
    loginBtn.disabled = false;
    loginBtn.textContent = "Login";
  }
});
