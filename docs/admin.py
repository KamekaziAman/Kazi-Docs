from django.contrib import admin
from .models import Category, Command


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'order', 'description']
    ordering = ['order', 'name']


@admin.register(Command)
class CommandAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'created_at', 'created_by']
    list_filter = ['category', 'created_at']
    search_fields = ['title', 'description', 'command']
    prepopulated_fields = {'slug': ('title',)}

