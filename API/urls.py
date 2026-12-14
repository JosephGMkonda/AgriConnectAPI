"""
URL configuration for API project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from .health import health

urlpatterns = [
    path('api/health/', health, name='health'),
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls')),
    path('api/userprofile/', include('Userprofile.urls')),

    path('api/', include('posts.urls')),
    path('api/', include('Follow.urls')),
    path('api/', include('Comments.urls')),

    path('api/', include('notifications.urls')),
    path('api/', include('questions_app.urls')),
    path('api/chat/', include('chat.urls')),
    path('api/', include('trends.urls')),


]
