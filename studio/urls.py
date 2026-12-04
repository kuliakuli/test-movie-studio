from django.urls import path
from . import views

urlpatterns = [
    path(
        "",
        views.home,
        name="home"
    ),

    path(
        "movies/",
        views.movie_list,
        name="movie_list"
    ),

    path(
        "movies/async/",
        views.async_movies,
        name="async_movies"
    ),

    path(
        "movies/create/",
        views.MovieCreateView.as_view(),
        name="movie_create"
    ),

    path(
        "movies/<int:pk>/",
        views.movie_detail,
        name="movie_detail"
    ),

    path(
        "movies/<int:pk>/edit/",
        views.MovieUpdateView.as_view(),
        name="movie_update"
    ),

    path(
        "movies/<int:pk>/delete/",
        views.MovieDeleteView.as_view(),
        name="movie_delete"
    ),

    path(
        "actors/",
        views.actor_search,
        name="actor_search"
    ),
]