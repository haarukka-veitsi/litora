from django.urls import path
from .views import MeView, UserPublicView

urlpatterns = [
    path('me/', MeView.as_view(), name='user-me'),
    path('<uuid:id>/', UserPublicView.as_view(), name='user-public'),
]
