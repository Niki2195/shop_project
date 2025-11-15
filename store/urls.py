from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('register/', views.register_page, name='register'),
    path('login/', views.login_page, name='login'),
    path('logout/',views.logout_user, name='logout'),
    path('profile/', views.profile_page, name='profile'),
    path('add-to-cart/<slug:slug>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_page, name='cart'),
    path('cart/increase/<slug:slug>/', views.cart_increase, name='cart_increase'),
    path('cart/decrease/<slug:slug>/', views.cart_decrease, name='cart_decrease'),
    path('cart/remove/<slug:slug>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout_page, name='checkout'),
    path('checkout/success/', views.checkout_success, name='checkout_success'),
    path('profile/increase/<int:order_id>/<int:item_id>/', views.profile_increase, name='profile_increase'),
    path('profile/decrease/<int:order_id>/<int:item_id>/', views.profile_decrease, name = 'profile_decrease'),
    path('profile/remove/<int:order_id>/<int:item_id>/', views.profile_remove, name= 'profile_remove'),
]