from django.core.management.base import BaseCommand
from core.models import Chef, Menu, Dish

class Command(BaseCommand):
    help = 'Load initial mock data for HomeFlavours'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("Starting to load mock data..."))

        # Chefs
        lakshmi, _ = Chef.objects.get_or_create(
            name="Chef Lakshmi",
            defaults={
                "bio": "Passing down recipes from three generations of Rayalaseema heritage, I cook with spices hand-ground in my village kitchen.",
                "cuisine": "Andhra",
                "location": "Rayalaseema",
                "speciality": "Authentic Spice Master",
                "photo": "https://images.unsplash.com/photo-1622461828382-57a6f4590e0f?auto=format&fit=crop&q=80&w=800",
                "rating": 4.9,
                "is_featured": True
            }
        )
        rahim, _ = Chef.objects.get_or_create(
            name="Chef Rahim",
            defaults={
                "bio": "Perfecting the art of Dum Biryani for over 20 years. Every grain of rice tells a story of patience and tradition.",
                "cuisine": "Mughlai",
                "location": "Old City",
                "speciality": "Biryani Expert",
                "photo": "https://images.unsplash.com/photo-1577219491135-ce391730fb2c?auto=format&fit=crop&q=80&w=800",
                "rating": 5.0,
                "is_featured": True
            }
        )
        meera, _ = Chef.objects.get_or_create(
            name="Chef Meera",
            defaults={
                "bio": "Bringing soulful, restorative South Indian soups and lentils to warm your heart and heal the body.",
                "cuisine": "South Indian",
                "location": "Mylapore",
                "speciality": "Healthy Heritage",
                "photo": "https://images.pexels.com/photos/3814446/pexels-photo-3814446.jpeg?auto=compress&cs=tinysrgb&w=800",
                "rating": 4.8,
                "is_featured": True
            }
        )
        kavita, _ = Chef.objects.get_or_create(
            name="Chef Kavita",
            defaults={
                "bio": "Preserving Grandma's secret everyday recipes. Bringing you the ultimate comfort food when you miss home the most.",
                "cuisine": "North Indian",
                "location": "Punjabi Bagh",
                "speciality": "Comfort Food Curries",
                "photo": "https://images.unsplash.com/photo-1583394838336-acd977736f90?auto=format&fit=crop&q=80&w=800",
                "rating": 4.9,
                "is_featured": True
            }
        )

        # Dishes
        Dish.objects.get_or_create(
            name="Chef Lakshmi’s Gongura Mutton",
            defaults={
                "description": "Tender mutton slow-cooked with tangy sorrel leaves and fiery Guntur chilies.",
                "price": 24.50,
                "category": "Non-Veg",
                "remaining": 10,
                "is_premium": True,
                "is_featured": True,
                "image": "https://images.unsplash.com/photo-1682622110397-37f6e928f890?auto=format&fit=crop&q=80&w=800",
                "rating": 4.9,
                "chef": lakshmi
            }
        )
        Dish.objects.get_or_create(
            name="Chef Rahim’s Dum Biryani",
            defaults={
                "description": "A fragrant, slow-cooked masterpiece of basmati rice, marinated meat, and saffron.",
                "price": 28.00,
                "category": "Non-Veg",
                "remaining": 15,
                "is_premium": True,
                "is_featured": True,
                "image": "https://images.unsplash.com/photo-1633945274405-b6c8069047b0?auto=format&fit=crop&q=80&w=800",
                "rating": 5.0,
                "chef": rahim
            }
        )
        Dish.objects.get_or_create(
            name="Chef Meera’s Authentic Rasam",
            defaults={
                "description": "A deeply comforting, tangy tamarind soup infused with black pepper and roasted cumin.",
                "price": 12.00,
                "category": "Veg",
                "remaining": 20,
                "is_premium": True,
                "is_featured": True,
                "image": "https://images.unsplash.com/photo-1548943487-a2e4f43bb285?auto=format&fit=crop&q=80&w=800",
                "rating": 4.8,
                "chef": meera
            }
        )
        Dish.objects.get_or_create(
            name="Chef Kavita’s Grandma Kadhi",
            defaults={
                "description": "Soul-soothing yogurt curry with crisp onion pakodas, finished with a ghee tempering.",
                "price": 14.50,
                "category": "Veg",
                "remaining": 12,
                "is_premium": True,
                "is_featured": True,
                "image": "https://images.pexels.com/photos/2474661/pexels-photo-2474661.jpeg?auto=compress&cs=tinysrgb&w=800",
                "rating": 4.9,
                "chef": kavita
            }
        )

        self.stdout.write(self.style.SUCCESS("Mock data loaded successfully!"))
