from core.models import ChefApplication

def chef_status_processor(request):
    if request.user.is_authenticated:
        # If they are already an approved chef, we don't need this
        if hasattr(request.user, 'chef_profile') and request.user.chef_profile.is_approved:
            return {'has_chef_application': False}
            
        # Check if they have an application
        has_app = ChefApplication.objects.filter(email=request.user.email).exists()
        return {'has_chef_application': has_app}
    return {'has_chef_application': False}

def cart_processor(request):
    cart_count = 0
    if request.user.is_authenticated:
        from core.models import Profile
        try:
            cart_count = sum(item.quantity for item in request.user.cart_items.all())
        except Exception:
            cart_count = 0
    return {'global_cart_count': cart_count}
