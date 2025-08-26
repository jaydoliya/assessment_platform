 
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from core.views import admin_dashboard, candidate_dashboard, start_test
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path('', RedirectView.as_view(url='/login/'), name='home'),  # Redirect root to login
    path('admin/', admin.site.urls),
    path('dashboard/admin/', admin_dashboard, name='admin_dashboard'),
    path('dashboard/candidate/', candidate_dashboard, name='candidate_dashboard'),
    path('test/<int:assignment_id>/', start_test, name='start_test'),
    path('login/', LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
]
