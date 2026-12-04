from django.contrib import admin

# Register your models here.

from django.contrib import admin
from .models import Movie, Actor, Director, Role


@admin.register(Director)
class DirectorAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "date_of_birth")
    search_fields = ("full_name", "awards")
    ordering = ("full_name",)


@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    list_display = (
        "id", "full_name",
        "date_of_birth", "citizenship"
    )
    list_filter = ("citizenship",)
    search_fields = ("full_name", "citizenship")


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = (
        "title", "year", "genre",
        "director__full_name", "budget"
    )

    list_filter = ("genre", "year", "director")

    search_fields = (
        "title", "genre", "description"
    )

    ordering = ("-year", "title")

    list_select_related = ("director",)

    autocomplete_fields = ("director",)

    readonly_fields = ("id",)

    fieldsets = (
        ("Основная информация", {
            "fields": ("id", "title", "year", "genre")
        }),
        ("Производство", {
            "fields": ("director", "budget")
        }),
        ("Дополнительная информация", {
            "fields": ("description",)
        }),
    )

    actions = ("reset_budget",)

    @admin.action(description="Сбросить бюджет фильмов")
    def reset_budget(self, request, queryset):
        count = queryset.update(budget=0)
        self.message_user(
            request,
            f"Обновлено фильмов: {count}"
        )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("movie", "actor", "role_name")
    search_fields = (
        "movie__title",
        "actor__full_name",
        "role_name"
    )
    list_filter = ("movie",)
    list_select_related = ("movie", "actor")
    autocomplete_fields = ("movie", "actor")
