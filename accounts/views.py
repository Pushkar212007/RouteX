from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from .forms import SignUpForm
from .models import User
# Create your views here.
class RoleAwareLoginView(LoginView):
    template_name = "accounts/login.html"

    def get_success_url(self):
        user = self.request.user
        if user.role == User.Role.PARTNER:
            return reverse_lazy("partners:dashboard")
        if user.role == User.Role.ADMIN:
            return reverse_lazy("admin:index")
        return reverse_lazy("orders:list")

def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if user.role == User.Role.PARTNER:
                from partners.models import DeliveryPartner
                DeliveryPartner.objects.create(user=user)
                return redirect("partners:dashboard")
            return redirect("orders:list")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})