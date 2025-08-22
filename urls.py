from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("doc/<int:doc_id>/", views.document_detail, name="document_detail"),
    path("doc/<int:doc_id>/ask/", views.ask_question, name="ask_question"),
]
