from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from core.views import analytics_view, dashboard_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard_view, name='dashboard'),
    path('analytics/', analytics_view, name='analytics'),
    path('patients/', include('patients.urls')),
    path('scheduling/', include('scheduling.urls')),
    path('billing/', include('billing.urls')),
    path('monitoring/', include('monitoring.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
