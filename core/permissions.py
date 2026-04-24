from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def group_required(*group_names):
    allowed = set(group_names)

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if user.is_superuser or user.groups.filter(name__in=allowed).exists():
                return view_func(request, *args, **kwargs)
            raise PermissionDenied

        return wrapped

    return decorator
