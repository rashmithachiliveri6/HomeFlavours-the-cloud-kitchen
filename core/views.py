from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Q, Sum, F
from .models import Chef, Dish, Profile, CartItem, Order, OrderItem
from .forms import UserSignupForm, UserLoginForm, ChefApplicationForm, DishUploadForm
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required

def index(request):
    featured_chefs = Chef.objects.filter(is_featured=True, is_approved=True)[:4]
    # Fetch the 4 newest featured/premium dishes for the homepage
    premium_dishes = Dish.objects.filter(is_premium=True, is_featured=True).select_related('chef').order_by('-created_at')[:4]
    
    context = {
        'featured_chefs': featured_chefs,
        'premium_dishes': premium_dishes,
    }
    return render(request, 'core/index.html', context)

def premium_dishes(request):
    # Get all premium dishes
    dishes = Dish.objects.filter(is_premium=True).select_related('chef')
    
    # Filtering
    chef_id = request.GET.get('chef')
    speciality = request.GET.get('speciality')
    category = request.GET.get('category')
    
    if chef_id:
        dishes = dishes.filter(chef_id=chef_id)
    if speciality:
        dishes = dishes.filter(chef__speciality=speciality)
    if category:
        dishes = dishes.filter(category=category)
        
    # Sorting
    sort = request.GET.get('sort')
    if sort == 'price_asc':
        dishes = dishes.order_by('price')
    elif sort == 'rating_desc':
        dishes = dishes.order_by('-rating')
        
    # Data for filters
    chefs = Chef.objects.filter(signature_dishes__is_premium=True).distinct()
    specialities = Chef.objects.filter(signature_dishes__is_premium=True).values_list('speciality', flat=True).distinct()
    categories = Dish.objects.filter(is_premium=True).values_list('category', flat=True).distinct()
    
    context = {
        'dishes': dishes,
        'chefs': chefs,
        'specialities': specialities,
        'categories': categories,
    }
    return render(request, 'core/premium_dishes.html', context)

def explore_chefs(request):
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    
    chefs = Chef.objects.filter(is_approved=True)
    
    if query:
        chefs = chefs.filter(Q(name__icontains=query) | Q(cuisine__icontains=query))
    if location:
        chefs = chefs.filter(location__icontains=location)
        
    # Get distinct locations for the filter dropdown
    locations = Chef.objects.filter(is_approved=True).values_list('location', flat=True).distinct()
    
    paginator = Paginator(chefs, 6) # 6 chefs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'locations': locations,
    }
    return render(request, 'core/explore_chefs.html', context)

def signup_view(request):
    if request.method == 'POST':
        form = UserSignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('login')
    else:
        form = UserSignupForm()
    return render(request, 'core/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username_or_email = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Check if it's an email and get the username
            from django.contrib.auth.models import User
            user_obj = User.objects.filter(email=username_or_email).first()
            if user_obj:
                username = user_obj.username
            else:
                username = username_or_email

            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('index')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    return render(request, 'core/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('index')

@login_required
def profile_view(request):
    profile = request.user.profile
    cart_items = request.user.cart_items.all().select_related('dish')
    liked_dishes = profile.liked_dishes.all()
    
    total_price = sum(item.dish.price * item.quantity for item in cart_items)
    
    context = {
        'profile': profile,
        'cart_items': cart_items,
        'liked_dishes': liked_dishes,
        'total_price': total_price,
    }
    return render(request, 'core/profile.html', context)


@login_required
def add_to_cart(request, dish_id):
    dish = get_object_or_404(Dish, id=dish_id)
    if dish.is_sold_out or dish.remaining <= 0:
        messages.error(request, f'Sorry, {dish.name} is sold out!')
        return redirect(request.META.get('HTTP_REFERER', 'premium_dishes'))
    
    quantity = 1
    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            quantity = 1
    
    # Cap quantity at available remaining
    quantity = min(quantity, dish.remaining)
    quantity = max(quantity, 1)
    
    cart_item, created = CartItem.objects.get_or_create(user=request.user, dish=dish)
    if not created:
        # Don't exceed remaining
        new_qty = cart_item.quantity + quantity
        cart_item.quantity = min(new_qty, dish.remaining)
    else:
        cart_item.quantity = quantity
    cart_item.save()
    messages.success(request, f'Added {quantity} x {dish.name} to your cart!')
    return redirect(request.META.get('HTTP_REFERER', 'premium_dishes'))

@login_required
def toggle_like(request, dish_id):
    dish = Dish.objects.get(id=dish_id)
    profile = request.user.profile
    if dish in profile.liked_dishes.all():
        profile.liked_dishes.remove(dish)
        messages.info(request, f'Removed {dish.name} from your favorites.')
    else:
        profile.liked_dishes.add(dish)
        messages.success(request, f'Added {dish.name} to your favorites!')
    return redirect(request.META.get('HTTP_REFERER', 'premium_dishes'))

def join(request):
    if request.method == 'POST':
        form = ChefApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save()
            
            # Create User immediately so they can log in to check status
            from django.contrib.auth.models import User
            user, created = User.objects.get_or_create(username=app.email, defaults={'email': app.email})
            if created:
                user.password = app.password
                user.is_active = True
                user.save()
            
            messages.success(request, 'Your application has been submitted. The admin will review it shortly.')
            return redirect('join')
    else:
        form = ChefApplicationForm()
    return render(request, 'core/join.html', {'form': form})

@login_required
def chef_dashboard(request):
    try:
        chef = request.user.chef_profile
    except Chef.DoesNotExist:
        # Check if they have a pending or rejected application
        from .models import ChefApplication
        app = ChefApplication.objects.filter(email=request.user.email).first()
        if app:
            if not app.reviewed:
                return render(request, 'core/application_status.html', {'status': 'pending'})
            elif not app.approved:
                return render(request, 'core/application_status.html', {'status': 'rejected', 'note': app.rejection_note})
        
        messages.error(request, 'You do not have a chef profile. Please apply to become a chef.')
        return redirect('join')
    
    if not chef.is_approved:
        return render(request, 'core/application_status.html', {'chef': chef, 'status': 'pending'})
    
    # Show Congrats Message if newly approved
    show_welcome = False
    if not chef.has_seen_welcome:
        show_welcome = True
        chef.has_seen_welcome = True
        chef.save()
        
    dishes = chef.signature_dishes.all()
    
    # Fetch active orders for this chef
    active_orders = OrderItem.objects.filter(chef=chef).order_by('-order__created_at')
    
    # Calculate total earnings from all delivered orders
    total_earnings = OrderItem.objects.filter(chef=chef, status='Delivered').aggregate(
        total=Sum(F('price') * F('quantity'))
    )['total'] or 0.00

    context = {
        'chef': chef,
        'dishes': dishes,
        'show_welcome': show_welcome,
        'active_orders': active_orders,
        'total_earnings': total_earnings,
    }
    return render(request, 'core/chef_dashboard.html', context)

@login_required
def upload_dish(request):
    try:
        chef = request.user.chef_profile
    except Chef.DoesNotExist:
        return redirect('join')
        
    if request.method == 'POST':
        form = DishUploadForm(request.POST, request.FILES)
        if form.is_valid():
            dish = form.save(commit=False)
            dish.chef = chef
            dish.is_premium = True # Auto-feature as premium to show on homepage
            dish.is_featured = True
            dish.save()
            messages.success(request, f'Dish "{dish.name}" uploaded successfully!')
            return redirect('chef_dashboard')
    else:
        form = DishUploadForm()
        
    return render(request, 'core/upload_dish.html', {'form': form})

def chef_detail(request, chef_id):
    chef = get_object_or_404(Chef, id=chef_id, is_approved=True)
    dishes = chef.signature_dishes.all().order_by('-created_at')
    
    context = {
        'chef': chef,
        'dishes': dishes,
    }
    return render(request, 'core/chef_detail.html', context)

@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user).select_related('dish', 'dish__chef')
    total = sum(item.dish.price * item.quantity for item in cart_items)
    return render(request, 'core/cart.html', {'cart_items': cart_items, 'total': total})

@login_required
def checkout_view(request):
    cart_items = CartItem.objects.filter(user=request.user).select_related('dish', 'dish__chef')
    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('cart')

    total = sum(item.dish.price * item.quantity for item in cart_items)

    if request.method == 'POST':
        address = request.POST.get('address')
        if not address:
            messages.error(request, "Delivery address is required.")
            return redirect('checkout')

        # Dummy payment accepted
        order = Order.objects.create(
            user=request.user,
            total_amount=total,
            delivery_address=address
        )

        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                dish=cart_item.dish,
                chef=cart_item.dish.chef,
                quantity=cart_item.quantity,
                price=cart_item.dish.price
            )
            # Deduct quantity from remaining
            dish = cart_item.dish
            dish.remaining = max(dish.remaining - cart_item.quantity, 0)
            if dish.remaining == 0:
                dish.is_sold_out = True
            dish.save()

        cart_items.delete()
        
        return redirect('order_success', tracking_id=order.tracking_id)

    return render(request, 'core/checkout.html', {'cart_items': cart_items, 'total': total})

@login_required
def order_success(request, tracking_id):
    order = get_object_or_404(Order, tracking_id=tracking_id, user=request.user)
    return render(request, 'core/order_success.html', {'order': order})

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at').prefetch_related('items', 'items__dish')
    return render(request, 'core/my_orders.html', {'orders': orders})

@login_required
def mark_delivered(request, item_id):
    try:
        chef = request.user.chef_profile
        if not chef.is_approved:
            return redirect('chef_dashboard')
    except Chef.DoesNotExist:
        return redirect('join')

    item = get_object_or_404(OrderItem, id=item_id, chef=chef)
    if request.method == 'POST':
        item.status = 'Delivered'
        item.save()
        messages.success(request, f"Order for {item.dish.name} marked as delivered!")
    return redirect('chef_dashboard')
