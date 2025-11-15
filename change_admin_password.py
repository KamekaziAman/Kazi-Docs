"""
Quick script to change admin password
Run with: python change_admin_password.py
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'terminal_docs.settings')
django.setup()

from django.contrib.auth.models import User

def change_password():
    username = input("Enter username (default: admin): ").strip() or 'admin'
    
    try:
        user = User.objects.get(username=username)
        print(f"\nChanging password for user: {username}")
        new_password = input("Enter new password: ").strip()
        
        if not new_password:
            print("Password cannot be empty!")
            return
        
        confirm_password = input("Confirm new password: ").strip()
        
        if new_password != confirm_password:
            print("Passwords do not match!")
            return
        
        user.set_password(new_password)
        user.save()
        print(f"\n✓ Password changed successfully for user: {username}")
        
    except User.DoesNotExist:
        print(f"✗ User '{username}' not found!")
        print("Available users:")
        for u in User.objects.all():
            print(f"  - {u.username}")

if __name__ == '__main__':
    change_password()

