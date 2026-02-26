from django.db import models
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid

class Chef(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='chef_profile', null=True, blank=True)
    name = models.CharField(max_length=100)
    bio = models.TextField()
    cuisine = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    city = models.CharField(max_length=100, blank=True, null=True)
    locality = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    experience = models.PositiveIntegerField(default=0)
    speciality = models.CharField(max_length=100, default='Home Chef')
    signature_dish = models.CharField(max_length=200, blank=True, null=True)
    
    # Hygiene Details
    veg_non_veg_separated = models.BooleanField(default=False)
    cleaning_checklist = models.BooleanField(default=False)
    water_source = models.CharField(max_length=100, blank=True, null=True)
    fssai_license = models.CharField(max_length=50, blank=True, null=True)
    
    # Capacity Details
    max_orders_per_day = models.PositiveIntegerField(default=5)
    available_slots = models.CharField(max_length=100, blank=True, null=True) # e.g., "Morning, Evening"
    
    # Bank Details
    bank_account_name = models.CharField(max_length=100, blank=True, null=True)
    upi_id = models.CharField(max_length=100, blank=True, null=True)

    photo = models.ImageField(upload_to='chefs/profiles/', blank=True, null=True)
    kitchen_photo_1 = models.ImageField(upload_to='chefs/kitchens/', blank=True, null=True)
    kitchen_photo_2 = models.ImageField(upload_to='chefs/kitchens/', blank=True, null=True)
    
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=5.0)
    is_featured = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=True)
    has_seen_welcome = models.BooleanField(default=False)

    @property
    def get_photo_url(self):
        if not self.photo:
            return ""
        if 'http' in self.photo.name:
            return self.photo.name
        return self.photo.url

    @property
    def get_kitchen_photo_1_url(self):
        if not self.kitchen_photo_1:
            return ""
        if 'http' in self.kitchen_photo_1.name:
            return self.kitchen_photo_1.name
        return self.kitchen_photo_1.url

    @property
    def get_kitchen_photo_2_url(self):
        if not self.kitchen_photo_2:
            return ""
        if 'http' in self.kitchen_photo_2.name:
            return self.kitchen_photo_2.name
        return self.kitchen_photo_2.url

    def __str__(self):
        return self.name

class Menu(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    chef = models.ForeignKey(Chef, on_delete=models.CASCADE, related_name='menus')

    def __str__(self):
        return f"{self.title} - {self.chef.name}"

class Dish(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    category = models.CharField(max_length=50, default='Main Course')
    
    # Detailed Dish Info
    DIETARY_CHOICES = [
        ('Veg', 'Vegetarian'),
        ('Non-Veg', 'Non-Vegetarian'),
        ('Vegan', 'Vegan'),
    ]
    SPICE_CHOICES = [
        ('Mild', 'Mild'),
        ('Medium', 'Medium'),
        ('Spicy', 'Spicy'),
        ('Extra Spicy', 'Extra Spicy'),
    ]
    
    dietary_preference = models.CharField(max_length=20, choices=DIETARY_CHOICES, default='Veg')
    spice_level = models.CharField(max_length=20, choices=SPICE_CHOICES, default='Medium')
    portion_size = models.CharField(max_length=50, default='Serves 1', help_text="e.g., Serves 1, 500g, 2 pieces")
    ingredients = models.TextField(blank=True, null=True, help_text="Main ingredients used (comma separated)")
    preparation_time = models.CharField(max_length=50, blank=True, null=True, help_text="e.g., 30 mins, 1 hour")
    
    remaining = models.PositiveIntegerField(default=0)
    is_sold_out = models.BooleanField(default=False)
    is_premium = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    image = models.ImageField(upload_to='dishes/', blank=True, null=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=5.0)
    chef = models.ForeignKey(Chef, on_delete=models.CASCADE, related_name='signature_dishes', null=True)
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name='dishes', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        verbose_name_plural = "Dishes"

    @property
    def get_image_url(self):
        if not self.image:
            return ""
        if 'http' in self.image.name:
            return self.image.name
        return self.image.url

    def __str__(self):
        return self.name


class ChefApplication(models.Model):
    email = models.EmailField()
    password = models.CharField(max_length=128)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    locality = models.CharField(max_length=100, blank=True, null=True)
    experience = models.PositiveIntegerField(default=0)
    
    cuisine = models.CharField(max_length=100, blank=True, null=True)
    speciality = models.CharField(max_length=100, blank=True, null=True)
    signature_dish = models.CharField(max_length=200, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    
    # Hygiene Details
    veg_non_veg_separated = models.BooleanField(default=False)
    cleaning_checklist = models.BooleanField(default=False)
    water_source = models.CharField(max_length=100, blank=True, null=True)
    fssai_license = models.CharField(max_length=50, blank=True, null=True)
    
    # Capacity Details
    max_orders_per_day = models.PositiveIntegerField(default=5)
    available_slots = models.CharField(max_length=100, blank=True, null=True)
    
    # Bank Details
    bank_account_name = models.CharField(max_length=100, blank=True, null=True)
    upi_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Media
    profile_photo = models.ImageField(upload_to='temp_chefs/profiles/', blank=True, null=True)
    kitchen_photo_1 = models.ImageField(upload_to='temp_chefs/kitchens/', blank=True, null=True)
    kitchen_photo_2 = models.ImageField(upload_to='temp_chefs/kitchens/', blank=True, null=True)

    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed = models.BooleanField(default=False)
    approved = models.BooleanField(default=False)
    rejection_note = models.TextField(blank=True, null=True)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def __str__(self):
        return f"Application: {self.name} <{self.email}>"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    about = models.TextField(blank=True, null=True)
    liked_dishes = models.ManyToManyField(Dish, blank=True, related_name='liked_by')

    @property
    def cart_count(self):
        return sum(item.quantity for item in self.user.cart_items.all())

    def __str__(self):
        return f"Profile for {self.user.username}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()

class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items')
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantity} x {self.dish.name} (User: {self.user.username})"

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    tracking_id = models.CharField(max_length=50, unique=True, default=uuid.uuid4)
    delivery_address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.tracking_id} by {self.user.username}"

class OrderItem(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Delivered', 'Delivered'),
    ]
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE)
    chef = models.ForeignKey(Chef, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.quantity} x {self.dish.name} for Order {self.order.tracking_id}"
