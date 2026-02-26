from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('explore/', views.explore_chefs, name='explore_chefs'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('add-to-cart/<int:dish_id>/', views.add_to_cart, name='add_to_cart'),
    path('toggle-like/<int:dish_id>/', views.toggle_like, name='toggle_like'),
    path('join/', views.join, name='join'),
    path('premium-dishes/', views.premium_dishes, name='premium_dishes'),
    path('chef/dashboard/', views.chef_dashboard, name='chef_dashboard'),
    path('chef/upload-dish/', views.upload_dish, name='upload_dish'),
    path('chef/<int:chef_id>/', views.chef_detail, name='chef_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('order-success/<str:tracking_id>/', views.order_success, name='order_success'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('chef/order/<int:item_id>/deliver/', views.mark_delivered, name='mark_delivered'),
]
