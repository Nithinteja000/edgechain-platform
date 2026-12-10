from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def admin_required(view_func):
    """Ensure the authenticated user has the 'admin' role."""
    @login_required
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if getattr(request.user, 'role', None) != 'admin':
            messages.error(request, 'Admin access required.')
            return redirect('monitoring:dashboard')
        return view_func(request, *args, **kwargs)

    return _wrapped
