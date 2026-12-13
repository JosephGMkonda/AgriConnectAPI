from django.urls import path
from . import views

urlpatterns = [
    path('eligible/', views.eligible_users, name='chat-eligible'),
    path('contacts/', views.contacts, name='chat-contacts'),
    path('conversations/', views.conversations, name='chat-conversations'),
    path('conversations/<int:conversation_id>/messages/', views.messages, name='chat-messages'),
    path('conversations/<int:conversation_id>/read/', views.mark_read, name='chat-mark-read'),
]
