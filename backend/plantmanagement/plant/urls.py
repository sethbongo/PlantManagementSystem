from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name='home'),
    path("plants/", views.PlantCreateView.as_view(), name="senddata"),
    path("plants/<int:pk>/", views.PlantUpdateView.as_view(), name="updatedata"),
    path("researchers/", views.ResearcherView.as_view(), name="researchers")
]
