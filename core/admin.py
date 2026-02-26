from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Profile, CartItem, ChefApplication, Chef, Dish, Order, OrderItem

# Inlines to show user data directly on the User page
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile Info'

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('added_at',)

# Re-define User admin to include the above inlines
admin.site.unregister(User)
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline, CartItemInline)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'last_login')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')

@admin.action(description='Approve selected chef applications')
def approve_applications(modeladmin, request, queryset):
    for app in queryset:
        if not app.reviewed:
            # Look up existing user by email first, then fall back to creating with username=email
            existing_user = User.objects.filter(email=app.email).first()
            if existing_user:
                user = existing_user
                # Ensure the password is synced
                if user.password != app.password:
                    user.password = app.password
                    user.save()
            else:
                user, created = User.objects.get_or_create(username=app.email, defaults={'email': app.email})
                if created:
                    user.password = app.password  # already hashed
                    user.is_active = True
                    user.save()
            
            # create Chef record with all details
            chef, chef_created = Chef.objects.get_or_create(user=user, defaults={
                'name': app.name,
                'bio': app.bio or '',
                'cuisine': app.cuisine or '',
                'location': f"{app.locality}, {app.city}",
                'city': app.city,
                'locality': app.locality,
                'phone': app.phone,
                'experience': app.experience,
                'speciality': app.speciality or 'Home Chef',
                'signature_dish': app.signature_dish,
                'veg_non_veg_separated': app.veg_non_veg_separated,
                'cleaning_checklist': app.cleaning_checklist,
                'water_source': app.water_source,
                'fssai_license': app.fssai_license,
                'max_orders_per_day': app.max_orders_per_day,
                'available_slots': app.available_slots,
                'bank_account_name': app.bank_account_name,
                'upi_id': app.upi_id,
                'is_approved': True,
                'has_seen_welcome': False, # Show congrats message on first login
            })
            
            if chef_created:
                # Copy images manually if needed
                if app.profile_photo:
                    chef.photo = app.profile_photo
                if app.kitchen_photo_1:
                    chef.kitchen_photo_1 = app.kitchen_photo_1
                if app.kitchen_photo_2:
                    chef.kitchen_photo_2 = app.kitchen_photo_2
                chef.save()

            app.reviewed = True
            app.approved = True
            app.save()

@admin.action(description='Reject selected chef applications')
def reject_applications(modeladmin, request, queryset):
    for app in queryset:
        # Look up existing user by email first, then fall back to creating with username=email
        existing_user = User.objects.filter(email=app.email).first()
        if existing_user:
            user = existing_user
        else:
            user, created = User.objects.get_or_create(username=app.email, defaults={'email': app.email})
            if created:
                user.password = app.password
                user.is_active = True
                user.save()
            else:
                if user.password != app.password:
                    user.password = app.password
                    user.save()
            
        app.reviewed = True
        app.approved = False
        if not app.rejection_note:
            app.rejection_note = "Your profile does not currently meet our community standards. Thank you for your interest."
        app.save()

@admin.register(ChefApplication)
class ChefApplicationAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'submitted_at', 'reviewed', 'approved')
    list_filter = ('reviewed', 'approved')
    search_fields = ('name', 'email')
    fields = ('name', 'email', 'phone', 'city', 'locality', 'experience', 'cuisine', 'speciality', 'signature_dish', 'bio', 'veg_non_veg_separated', 'cleaning_checklist', 'water_source', 'fssai_license', 'max_orders_per_day', 'available_slots', 'profile_photo', 'kitchen_photo_1', 'kitchen_photo_2', 'reviewed', 'approved', 'rejection_note')
    actions = [approve_applications, reject_applications]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.reviewed:
            if obj.approved:
                # Look up existing user by email first, then fall back to creating with username=email
                existing_user = User.objects.filter(email=obj.email).first()
                if existing_user:
                    user = existing_user
                    if user.password != obj.password:
                        user.password = obj.password
                        user.save()
                else:
                    user, created = User.objects.get_or_create(username=obj.email, defaults={'email': obj.email})
                    if created:
                        user.password = obj.password
                        user.is_active = True
                        user.save()
                    else:
                        if user.password != obj.password:
                            user.password = obj.password
                            user.save()
                
                chef, chef_created = Chef.objects.get_or_create(user=user, defaults={
                    'name': obj.name,
                    'bio': obj.bio or '',
                    'cuisine': obj.cuisine or '',
                    'location': f"{obj.locality}, {obj.city}",
                    'city': obj.city,
                    'locality': obj.locality,
                    'phone': obj.phone,
                    'experience': obj.experience,
                    'speciality': obj.speciality or 'Home Chef',
                    'signature_dish': obj.signature_dish,
                    'veg_non_veg_separated': obj.veg_non_veg_separated,
                    'cleaning_checklist': obj.cleaning_checklist,
                    'water_source': obj.water_source,
                    'fssai_license': obj.fssai_license,
                    'max_orders_per_day': obj.max_orders_per_day,
                    'available_slots': obj.available_slots,
                    'bank_account_name': obj.bank_account_name,
                    'upi_id': obj.upi_id,
                    'is_approved': True,
                    'has_seen_welcome': False,
                })
                
                if chef_created:
                    if obj.profile_photo:
                        chef.photo = obj.profile_photo
                    if obj.kitchen_photo_1:
                        chef.kitchen_photo_1 = obj.kitchen_photo_1
                    if obj.kitchen_photo_2:
                        chef.kitchen_photo_2 = obj.kitchen_photo_2
                    chef.save()
            else:
                user, created = User.objects.get_or_create(username=obj.email, defaults={'email': obj.email})
                if created:
                    user.password = obj.password
                    user.is_active = True
                    user.save()
                else:
                    if user.password != obj.password:
                        user.password = obj.password
                        user.save()
                if not obj.rejection_note:
                    obj.rejection_note = "Your profile does not currently meet our community standards. Thank you for your interest."
                    obj.save()

admin.site.register(Chef)
admin.site.register(Dish)
admin.site.register(Order)
admin.site.register(OrderItem)
