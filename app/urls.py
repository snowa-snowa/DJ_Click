from django.urls import path
from .views import click_transaction

urlpatterns = [
    path('', click_transaction, name='click_transaction')
]
