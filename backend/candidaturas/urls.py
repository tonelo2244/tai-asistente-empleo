from django.urls import path
from . import views

urlpatterns = [
    path('',           views.candidaturas_lista),
    path('<int:pk>/',  views.candidatura_detalle),
]
