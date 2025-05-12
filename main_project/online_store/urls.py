from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs
    path('register/', views.signup_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.root_redirect, name='root_redirect'),  # Root path

    # Seller product management
    path('seller/', views.seller_home, name='seller_home'),
    path('addproduct/', views.add_product_page, name='add_product'),
    path('seller/products/', views.seller_products, name='seller_products'),
    path('api/products/create/', views.create_product, name='create_product'),
    path('api/products/<int:product_id>/update/', views.update_product, name='update_product'),
    path('api/products/<int:product_id>/delete/', views.delete_product, name='delete_product'),

    # Home page
    path('home/', views.home_view, name='home'), 
    path('product/<int:id>/', views.product_view, name='product'),
    path('search/', views.search_products, name='search'), 
    path('price_filter/', views.price_filter, name='price_filter'), 
    
    # Cart
    path('cart/', views.cart_view, name='cart'), 
    path('cart/update/<int:cart_item_id>/<str:action>/', views.update_cart_item, name='update_cart_item'),
    path('cart/delete/<int:cart_item_id>/', views.delete_cart_item, name='delete_cart_item'),
    path('add_to_cart/', views.add_cart, name="add_to_cart"), 

    # Checkout 
    path('checkout/', views.checkout, name='checkout'), 
    path('confirm_purchase/', views.confirm_purchase, name='confirm_purchase'), 
    path('order_sucess/', views.order_success, name='order_success')

]
