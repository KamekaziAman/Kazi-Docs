from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Command, Category, CommandGroup


def home(request):
    """Home page with list of all commands"""
    commands = Command.objects.all()
    categories = Category.objects.all()

    # Search functionality
    query = request.GET.get("q")
    if query:
        commands = commands.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(command__icontains=query)
        )

    # Category filter
    category_slug = request.GET.get("category")
    if category_slug:
        commands = commands.filter(category__name=category_slug)

    context = {
        "commands": commands,
        "categories": categories,
        "query": query,
        "selected_category": category_slug,
    }
    return render(request, "docs/home.html", context)


def command_detail(request, slug):
    """Detail page for a specific command"""
    command = get_object_or_404(
        Command.objects.prefetch_related("command_groups"), slug=slug
    )
    return render(request, "docs/command_detail.html", {"command": command})


def login_view(request):
    """Login page for admin users"""
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Logged in successfully!")
            return redirect("home")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "docs/login.html")


def about(request):
    """About page"""
    return render(request, "docs/about.html")


@login_required
@require_POST
def create_category(request):
    """AJAX endpoint to create a new category."""
    name = request.POST.get("name")
    description = request.POST.get("description", "")
    if not name:
        return JsonResponse({"ok": False, "error": "Name is required."}, status=400)

    cat, created = Category.objects.get_or_create(
        name=name, defaults={"description": description}
    )
    return JsonResponse(
        {"ok": True, "id": cat.id, "name": cat.name, "created": created}
    )


@login_required
@require_POST
def delete_category(request, pk):
    """AJAX endpoint to delete a category if unused."""
    try:
        cat = Category.objects.get(pk=pk)
    except Category.DoesNotExist:
        return JsonResponse({"ok": False, "error": "Category not found."}, status=404)

    if cat.commands.exists():
        return JsonResponse(
            {"ok": False, "error": "Category has commands and cannot be deleted."},
            status=400,
        )

    cat.delete()
    return JsonResponse({"ok": True})


@login_required
def command_create(request):
    """Create a new command (admin only)"""
    if request.method == "POST":
        title = request.POST.get("title")
        slug = request.POST.get("slug")
        description = request.POST.get("description")
        category_id = request.POST.get("category")

        category = None
        if category_id:
            try:
                category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                messages.error(request, "Selected category does not exist.")

        try:
            # Create the main command
            command = Command.objects.create(
                title=title,
                slug=slug,
                description=description,
                command="",  # This will be set to the first command group's command
                category=category,
                created_by=request.user,
            )

            # Process command groups
            command_groups = []
            group_index = 0

            while True:
                group_data = request.POST.get(f"command_groups[{group_index}][command]")
                if not group_data:
                    break

                caption = request.POST.get(f"command_groups[{group_index}][caption]")
                paragraph = request.POST.get(
                    f"command_groups[{group_index}][paragraph]"
                )

                command_groups.append(
                    CommandGroup(
                        command=command,
                        caption=caption,
                        paragraph=paragraph,
                        command_text=group_data,
                        order=group_index,
                    )
                )

                # Set the first command as the main command's command field
                if group_index == 0:
                    command.command = group_data
                    command.save()

                group_index += 1

            # Bulk create all command groups
            if command_groups:
                CommandGroup.objects.bulk_create(command_groups)

            messages.success(request, "Command created successfully!")
            return redirect("home")
        except Exception as e:
            messages.error(request, f"Error creating command: {str(e)}")

    categories = Category.objects.all()
    return render(
        request,
        "docs/command_form.html",
        {"categories": categories, "action": "Create"},
    )


@login_required
def command_edit(request, slug):
    """Edit an existing command (admin only)"""
    command = get_object_or_404(
        Command.objects.prefetch_related("command_groups"), slug=slug
    )

    if request.method == "POST":
        command.title = request.POST.get("title")
        command.slug = request.POST.get("slug")
        command.description = request.POST.get("description")
        category_id = request.POST.get("category")

        command.category = None
        if category_id:
            try:
                command.category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                messages.error(request, "Selected category does not exist.")

        try:
            # Update the main command object
            command.save()

            # Delete existing command groups
            command.command_groups.all().delete()

            # Process command groups
            command_groups = []
            group_index = 0

            while True:
                group_data = request.POST.get(f"command_groups[{group_index}][command]")
                if not group_data:
                    break

                caption = request.POST.get(f"command_groups[{group_index}][caption]")
                paragraph = request.POST.get(
                    f"command_groups[{group_index}][paragraph]"
                )

                command_groups.append(
                    CommandGroup(
                        command=command,
                        caption=caption,
                        paragraph=paragraph,
                        command_text=group_data,
                        order=group_index,
                    )
                )

                # Set the first command as the main command's command field
                if group_index == 0:
                    command.command = group_data
                    command.save()

                group_index += 1

            # Bulk create new command groups
            if command_groups:
                CommandGroup.objects.bulk_create(command_groups)

            messages.success(
                request, f"Command '{command.title}' updated successfully."
            )
            return redirect("command_detail", slug=command.slug)
        except Exception as e:
            messages.error(request, f"Error updating command: {str(e)}")
            return redirect("command_edit", slug=command.slug)

        try:
            command.save()
            messages.success(request, "Command updated successfully!")
            return redirect("command_detail", slug=command.slug)
        except Exception as e:
            messages.error(request, f"Error updating command: {str(e)}")

    categories = Category.objects.all()
    return render(
        request,
        "docs/command_form.html",
        {"command": command, "categories": categories, "action": "Edit"},
    )


@login_required
def command_delete(request, slug):
    """Delete a command (admin only)"""
    command = get_object_or_404(Command, slug=slug)

    if request.method == "POST":
        command.delete()
        messages.success(request, "Command deleted successfully!")
        return redirect("home")

    return render(request, "docs/command_confirm_delete.html", {"command": command})
