from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    """Category for organizing commands"""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0, help_text="Order in sidebar")

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Command(models.Model):
    """Windows Terminal command documentation"""

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    command = models.CharField(
        max_length=500, help_text="The actual command"
    )  # Keep for backwards compatibility
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="commands",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="commands"
    )


class CommandGroup(models.Model):
    """Group of related commands within a command entry"""

    command = models.ForeignKey(
        Command, on_delete=models.CASCADE, related_name="command_groups"
    )
    caption = models.CharField(max_length=200)
    paragraph = models.TextField(blank=True)
    command_text = models.CharField(max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "Command Group"
        verbose_name_plural = "Command Groups"

    def __str__(self):
        return f"{self.command.title} - {self.caption}"
