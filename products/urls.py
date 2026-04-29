from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('category/<int:category_id>/', views.home, name='category_detail'),
    path('create-order/', views.create_order, name='create_order'),
]