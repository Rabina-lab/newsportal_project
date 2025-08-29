
from django.shortcuts import render, redirect
from django.contrib.auth import login
from accounts.forms import RegistrationForm

def register_view(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()           # Save the new user
            login(request, user)         # Log the user in right after registration
            return redirect('home')      # Redirect to homepage or wherever you want
    else:
        form = RegistrationForm()

    return render(request, 'registration/register.html', {'form': form})
