from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs
    path('register/', views.signup_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.root_redirect, name='root_redirect'),  # Root path

    # Seller product management
    path('seller/products/', views.seller_products, name='seller_products'),
    path('api/products/create/', views.create_product, name='create_product'),
    path('api/products/<int:product_id>/update/', views.update_product, name='update_product'),
    path('api/products/<int:product_id>/delete/', views.delete_product, name='delete_product'),

    # Home page
    path('home/', views.home_view, name='home'), 
    path('product/<int:id>/', views.product_view, name='product'),
    path('search/', views.search_products, name='search'), 
    path('price_filter/', views.price_filter, name='price_filter'), 
    path('cart/', views.cart, name='cart')
]
