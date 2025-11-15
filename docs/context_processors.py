from django.db import OperationalError
from .models import Category


def categories(request):
    """Make categories available to all templates"""
    try:
        categories_list = Category.objects.all().order_by('order', 'name')
    except OperationalError:
        # Database tables don't exist yet (migrations not run)
        categories_list = Category.objects.none()
    return {
        'categories': categories_list
    }

