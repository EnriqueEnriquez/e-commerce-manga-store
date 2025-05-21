from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db import models
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json
from .models import Product, Category, CartItem, Order, OrderItem
from .forms import UserSignupForm, UserLoginForm
from django.views.decorators.http import require_GET
from django.shortcuts import redirect
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required

# Authentication views
def root_redirect(request):
    if request.user.is_authenticated:
        return redirect('seller_home' if request.user.is_seller() else 'home')
    else:
        return redirect('login')

def product_info_page(request):
    return render(request, 'productinfopage.html')        


def signup_view(request):
    if request.method == 'POST':
        form = UserSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if user.is_seller():
                return redirect('seller_home')
            return redirect('home')
    else:
        form = UserSignupForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    error = None
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if user.is_seller():
                    return redirect('seller_home')
                return redirect('home')
            else:
                error = "Invalid username or password."
    else:
        form = UserLoginForm()
    return render(request, 'login.html', {'form': form, 'error': error})

@login_required
def seller_home(request):
    if not request.user.is_seller():
        return redirect('home')

    products = Product.objects.filter(seller=request.user)
    categories = Category.objects.all() 
    return render(request, 'sellerhome.html', {
        'products': products,
        'categories': categories 
    })

# Seller Add Product Page
@login_required
def add_product_page(request):
    if not request.user.is_seller():
        return redirect('home')
    return render(request, 'addproduct.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def home_view(request):
    if not request.user.is_buyer():
        return redirect('seller_home')
    list(messages.get_messages(request))
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})

# Seller product management
@login_required
def seller_products(request):
    if not request.user.is_seller():
        return redirect('home')
    
    products = Product.objects.filter(seller=request.user)
    return render(request, 'seller_products.html', {'products': products})

# API endpoint to create a new product
@login_required
@require_http_methods(["POST"])
def create_product(request):
    if not request.user.is_seller():
        return JsonResponse({'error': 'Only sellers can create products'}, status=403)
    
    try:
        data = json.loads(request.body)
        category = Category.objects.get(id=data.get('category_id'))
        
        product = Product.objects.create(
            seller=request.user,
            name=data.get('name'),
            price=data.get('price'),
            category=category,
            stock=data.get('stock', 0)
        )
        
        return JsonResponse({
            'id': product.id,
            'name': product.name,
            'price': str(product.price),
            'success': True
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# API endpoint to update a product
@login_required
@require_http_methods(["PUT"])
def update_product(request, product_id):
    if not request.user.is_seller():
        return JsonResponse({'error': 'Only sellers can update products'}, status=403)
    
    try:
        product = Product.objects.get(id=product_id, seller=request.user)
        data = json.loads(request.body)
        
        product.name = data.get('name', product.name)
        product.price = data.get('price', product.price)
        product.stock = data.get('stock', product.stock)
        
        if 'category_id' in data:
            product.category = Category.objects.get(id=data.get('category_id'))
        
        product.save()
        
        return JsonResponse({
            'id': product.id,
            'name': product.name,
            'price': str(product.price),
            'success': True
        })
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# API endpoint to delete a product
@login_required
@require_http_methods(["DELETE"])
def delete_product(request, product_id):
    if not request.user.is_seller():
        return JsonResponse({'error': 'Only sellers can delete products'}, status=403)
    
    try:
        product = Product.objects.get(id=product_id, seller=request.user)
        product.delete()
        return JsonResponse({'success': True})
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
    
@require_GET
def get_products(request):
    products = Product.objects.all().values('id', 'name', 'price', 'stock')
    return JsonResponse(list(products), safe=False)

@require_GET
def get_product_detail(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
        data = {
            'id': product.id,
            'name': product.name,
            'price': str(product.price),
            'stock': product.stock,
            'category': product.category.name if product.category else None,
            'seller': product.seller.username
        }
        return JsonResponse(data)
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)

@login_required   
def product_view(request, id):
    if not request.user.is_buyer():
        return redirect('seller_home')
    product = get_object_or_404(Product, id=id)
    return render(request, 'product.html', {'product': product})

@login_required
def search_products(request):
    if not request.user.is_buyer():
        return redirect('seller_home')
    query = request.GET.get('search') 
    selected_categories = request.GET.getlist('category')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price') 
    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if selected_categories:
        products = products.filter(category__name__in=selected_categories)

    if min_price:
        products = products.filter(price__gte=min_price)

    if max_price:
        products = products.filter(price__lte=max_price)

    categories = Category.objects.all()

    return render(request, 'search.html', {'products': products, 'query': query, 'categories': categories, 'selected_categories': selected_categories, 'min_price':min_price, 'max_price': max_price})

@login_required
def seller_search_products(request):
    if not request.user.is_seller():
        return redirect('home')

    query = request.GET.get('search') 
    selected_categories = request.GET.getlist('category')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price') 

    # Only fetch products for the logged-in seller
    products = Product.objects.filter(seller=request.user)

    if query:
        products = products.filter(name__icontains=query)

    if selected_categories:
        products = products.filter(category__name__in=selected_categories)

    if min_price:
        products = products.filter(price__gte=min_price)

    if max_price:
        products = products.filter(price__lte=max_price)

    categories = Category.objects.all()

    return render(request, 'sellerhome.html', {
        'products': products,
        'query': query,
        'categories': categories,
        'selected_categories': selected_categories,
        'min_price': min_price,
        'max_price': max_price
    })


@login_required
def price_filter(request):
    if not request.user.is_buyer():
        return redirect('seller_home')
    
    min_price = request.GET.get('min')
    max_price = request.GET.get('max')
    products = Product.objects.all()

    if min_price and max_price:
        products = products.filter(price__gte=min_price, price__lte=max_price)
    elif min_price:
        products = products.filter(price__gte=min_price)
    elif max_price:
        products = products.filter(price__lte=max_price)

    return render(request, 'home.html', {'products': products})

# ---- Cart ----
@login_required
def cart_view(request): 
    if not request.user.is_buyer():
        return redirect('seller_home')
    
    cart_items = CartItem.objects.filter(buyer=request.user)

    total_quantity = sum(item.quantity for item in cart_items)
    total_price = sum(item.subtotal for item in cart_items)

    context = {
        'cart_items' : cart_items, 
        'total_quantity' : total_quantity, 
        'total_price' : total_price
    }

    return render(request, 'cart.html', context)

@login_required
def add_cart(request):
    if not request.user.is_buyer():
        return redirect('seller_home')
    
    if request.method == 'POST': 
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity'))

        product = get_object_or_404(Product, id=product_id)

        if product.stock == 0:
            messages.error(request, 'Sorry, there is no stock right now for this product.')
            return redirect('product', id=product.id); 

        if quantity > product.stock: 
            messages.error(request, 'Invalid quantity. Stock not sufficient')
            return redirect('product', id=product.id); 
    
        cart_item, created = CartItem.objects.get_or_create(
            buyer=request.user, 
            product=product, 
            defaults={'quantity': quantity}
        )

        if not created: 
            if cart_item.quantity + quantity > product.stock:
                messages.error(request, 'Adding this exceeds available stock.')
                return redirect('product', id=product.id)
            cart_item.quantity += quantity
            cart_item.save()

        messages.success(request, 'Item successfully added to cart.')
        return redirect('product', id=product.id)

@login_required
def update_cart_item(request, cart_item_id, action): 
    if not request.user.is_buyer():
        return redirect('seller_home')
    
    cart_item = get_object_or_404(CartItem, id=cart_item_id, buyer=request.user)

    if action == 'increase': 
        cart_item.quantity += 1
    elif action == 'decrease': 
        if cart_item.quantity > 1: 
            cart_item.quantity -= 1
        else: 
            cart_item.delete()
            return redirect('cart')
        
    cart_item.save()
    return redirect('cart')
        
@login_required
def delete_cart_item(request, cart_item_id): 
    if not request.user.is_buyer():
        return redirect('seller_home')
    
    cart_item = get_object_or_404(CartItem, id=cart_item_id, buyer=request.user)
    cart_item.delete()
    return redirect('cart')

# --- Checkout ---

@login_required
def checkout(request): 
    if not request.user.is_buyer():
        return redirect('seller_home')
    cart_items = CartItem.objects.filter(buyer=request.user)

    if not cart_items.exists():
        return redirect('cart')
    
    total_price = sum(item.subtotal for item in cart_items)
    total_quantity = sum(item.quantity for item in cart_items)

    not_enough_stock_list = ""

    for item in cart_items:
        if item.quantity > item.product.stock:
            if(not_enough_stock_list == ""): 
                not_enough_stock_list += str(item.product.name)
            else: 
                not_enough_stock_list += ", " + str(item.product.name) 
            

    if not_enough_stock_list != "": 
        messages.error(request, f'Not enough stock for {not_enough_stock_list}.')
        return redirect('cart')

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'total_quantity': total_quantity,
    }
    return render(request, 'checkout.html', context)

def confirm_purchase(request): 
    if not request.user.is_buyer():
        return redirect('seller_home')
    
    if request.method == 'POST': 
        cart_items = CartItem.objects.filter(buyer=request.user)

        if not cart_items.exists():
            return redirect('cart')
        
        order = Order.objects.create(
            buyer=request.user, 
            total_amount = sum(item.subtotal for item in cart_items), 
            shipping_address = request.user.address
        )

        for item in cart_items: 
            OrderItem.objects.create(
                order=order, 
                product= item.product, 
                quantity = item.quantity,
                price = item.product.price
            )
            item.product.stock -= item.quantity 
            item.product.save()

        cart_items.delete()

        return redirect('order_success')
    
    return redirect('checkout')
        
def order_success(request):
    if not request.user.is_buyer():
        return redirect('seller_home')
    
    return render(request, 'order_success.html')


@csrf_exempt
@login_required
def edit_product_view(request, product_id):
    """View for updating a product (PUT request via fetch API)"""
    if not request.user.is_seller():
        return JsonResponse({'success': False, 'message': 'Unauthorized'}, status=403)

    product = get_object_or_404(Product, id=product_id, seller=request.user)

    if request.method == 'PUT':
        try:
            data = json.loads(request.body)

            product.name = data.get('name', product.name)
            product.author = data.get('author', product.author)
            product.price = data.get('price', product.price)
            product.stock = data.get('stock', product.stock)

            category_id = data.get('category_id')
            if category_id:
                category = Category.objects.filter(id=category_id).first()
                if category:
                    product.category = category

            product.save()

            return JsonResponse({'success': True, 'message': 'Product updated successfully'})
        except Exception as e:
            print(f"Error updating product: {str(e)}") 
            return JsonResponse({'success': False, 'message': str(e)})

    return JsonResponse({'success': False, 'message': 'Invalid method'}, status=405)

@csrf_exempt 
@login_required
def delete_product_view(request, product_id):
    """View for deleting a product (DELETE request via fetch API)"""
    if not request.user.is_seller():
        return JsonResponse({'success': False, 'message': 'Unauthorized'}, status=403)
    
    if request.method == 'DELETE':
        try:
            product = get_object_or_404(Product, id=product_id, seller=request.user)
            product.delete()
            return JsonResponse({'success': True, 'message': 'Product deleted successfully'})
        except Exception as e:
            print(f"Error deleting product: {str(e)}")
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Invalid method'}, status=405)

@login_required
def create_product_view(request):
    """Handle product creation via form submission"""
    if not request.user.is_seller():
        return redirect('home')
    
    if request.method == 'POST':
        try:
            category_id = request.POST.get('category_id')
            category = None
            if category_id:
                category = Category.objects.get(id=category_id)
            
            # Create product 
            product = Product.objects.create(
                seller=request.user,
                name=request.POST.get('name'),
                author=request.POST.get('author'),
                price=request.POST.get('price'),
                category=category,
                stock=request.POST.get('stock', 0)
            )
            
            # Handle image upload 
            if 'image' in request.FILES:
                product.image = request.FILES['image']
                product.save()
            
            messages.success(request, 'Product created successfully!')
            return redirect('seller_home')
            
        except Exception as e:
            messages.error(request, f'Error creating product: {str(e)}')
            return redirect('add_product_page')
    
    return redirect('add_product_page')

@login_required
def add_product_page(request):
    if not request.user.is_seller():
        return redirect('home')
    
    categories = Category.objects.all()
    return render(request, 'addproduct.html', {'categories': categories})

@login_required
def seller_product_info(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    total_sales = OrderItem.objects.filter(product=product).aggregate(total_quantity=models.Sum('quantity'))['total_quantity'] or 0

    sales_history = OrderItem.objects.filter(product=product).select_related('order__buyer', 'product')

    for sale in sales_history:
        sale.total_price = sale.quantity * sale.price

    return render(request, 'sellerproductinfo.html', {
        'product': product,
        'total_sales': total_sales,
        'sales_history': sales_history
    })