from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from accounts import views as accounts_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', accounts_views.accueil, name='home'),
    path('accounts/', include('accounts.urls')),
    path('accounts/', include('allauth.urls')),  # URLs pour allauth (Google OAuth)
    path('matching/', include('matching.urls')),
    path('messaging/', include('messaging.urls')),
    path('temoignages/', include('testimonials.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
