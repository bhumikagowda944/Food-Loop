from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.views import View
from accounts.forms.login import LoginForm


class LoginView(View):

    def get(self, request):
        form = LoginForm(request)
        return render(request, "accounts/login.html", {"form": form})

    def post(self, request):
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect("dashboard")

        return render(request, "accounts/login.html", {"form": form})