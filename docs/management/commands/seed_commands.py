from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from docs.models import Category, Command


class Command(BaseCommand):
    help = 'Seed the database with example Windows Terminal commands'

    def handle(self, *args, **options):
        # Create or get admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user (username: admin, password: admin123)'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists'))

        # Create categories
        categories_data = [
            {'name': 'Navigation', 'description': 'Commands for navigating directories', 'order': 1},
            {'name': 'File Operations', 'description': 'Commands for file manipulation', 'order': 2},
            {'name': 'Directory Operations', 'description': 'Commands for directory management', 'order': 3},
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {category.name}'))

        # Create commands
        commands_data = [
            {
                'title': 'cd',
                'slug': 'cd',
                'description': 'Changes the current directory to the specified path. If no path is specified, it displays the current directory.',
                'command': 'cd [path]',
                'category': 'Navigation',
            },
            {
                'title': 'ls',
                'slug': 'ls',
                'description': 'Lists files and directories in the current directory. Equivalent to the "dir" command in traditional Windows Command Prompt.',
                'command': 'ls [options] [path]',
                'category': 'File Operations',
            },
            {
                'title': 'mkdir',
                'slug': 'mkdir',
                'description': 'Creates a new directory (folder) at the specified path. Can create multiple directories at once.',
                'command': 'mkdir [path]',
                'category': 'Directory Operations',
            },
            {
                'title': 'pwd',
                'slug': 'pwd',
                'description': 'Prints the current working directory. Shows the full path of the directory you are currently in.',
                'command': 'pwd',
                'category': 'Navigation',
            },
            {
                'title': 'rm',
                'slug': 'rm',
                'description': 'Removes (deletes) files or directories. Use with caution as deleted files cannot be easily recovered.',
                'command': 'rm [options] [file/directory]',
                'category': 'File Operations',
            },
            {
                'title': 'cp',
                'slug': 'cp',
                'description': 'Copies files or directories from one location to another. Can copy multiple files at once.',
                'command': 'cp [source] [destination]',
                'category': 'File Operations',
            },
            {
                'title': 'mv',
                'slug': 'mv',
                'description': 'Moves or renames files and directories. Can be used to move files to a different location or rename them in place.',
                'command': 'mv [source] [destination]',
                'category': 'File Operations',
            },
            {
                'title': 'touch',
                'slug': 'touch',
                'description': 'Creates a new empty file or updates the timestamp of an existing file.',
                'command': 'touch [filename]',
                'category': 'File Operations',
            },
            {
                'title': 'cat',
                'slug': 'cat',
                'description': 'Displays the contents of a file. Can also be used to concatenate multiple files.',
                'command': 'cat [filename]',
                'category': 'File Operations',
            },
            {
                'title': 'rmdir',
                'slug': 'rmdir',
                'description': 'Removes an empty directory. To remove a directory with contents, use "rm -r" instead.',
                'command': 'rmdir [directory]',
                'category': 'Directory Operations',
            },
        ]

        created_count = 0
        for cmd_data in commands_data:
            category_name = cmd_data.pop('category')
            category = categories.get(category_name)
            
            command, created = Command.objects.get_or_create(
                slug=cmd_data['slug'],
                defaults={
                    **cmd_data,
                    'category': category,
                    'created_by': admin_user,
                }
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created command: {command.title}'))

        self.stdout.write(self.style.SUCCESS(f'\nSuccessfully seeded {created_count} new commands!'))
        self.stdout.write(self.style.SUCCESS(f'Total commands in database: {Command.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Total categories: {Category.objects.count()}'))

