import asyncio
import time
import httpx
from asgiref.sync import sync_to_async
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import Director, Actor, Movie, Role
from .forms import MovieForm
from django.core.paginator import Paginator
from .forms import MovieFilterForm
from django.views.generic import (
    CreateView,
    UpdateView,
    DeleteView
)
from django.urls import reverse_lazy
from django.contrib import messages

def home(request):
    return render(request, 'studio/home.html', {
        'directors': Director.objects.all(), 'actors': Actor.objects.all(),
        'movies': Movie.objects.select_related('director').all(),
        'roles': Role.objects.select_related('movie', 'actor').all(),
    })


def movie_list(request):
    movies = Movie.objects.select_related(
        "director"
    ).all()

    form = MovieFilterForm(request.GET or None)

    q = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "").strip()

    if q:
        movies = movies.filter(
            Q(title__icontains=q) |
            Q(description__icontains=q)
        )

    if genre:
        movies = movies.filter(
            genre__icontains=genre
        )

    if form.is_valid():
        director = form.cleaned_data["director"]
        year_from = form.cleaned_data["year_from"]
        year_to = form.cleaned_data["year_to"]

        if director:
            movies = movies.filter(
                director=director
            )

        if year_from is not None:
            movies = movies.filter(
                year__gte=year_from
            )

        if year_to is not None:
            movies = movies.filter(
                year__lte=year_to
            )

    movies = movies.order_by("-year", "title")

    paginator = Paginator(movies, 5)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    params = request.GET.copy()
    params.pop("page", None)

    return render(
        request,
        "studio/movie_list.html",
        {
            "form": form,
            "movies": page_obj,
            "page_obj": page_obj,
            "query_params": params.urlencode(),
        }
    )

def movie_detail(request, pk):
    movie = get_object_or_404(Movie.objects.select_related('director'), pk=pk)
    return render(request, 'studio/movie_detail.html', {'movie': movie, 'roles': Role.objects.filter(movie=movie).select_related('actor')})


def actor_search(request):
    name = request.GET.get('name', '').strip()
    actors = Actor.objects.all()
    if name:
        actors = actors.filter(Q(full_name__icontains=name))
    return render(request, 'studio/actor_search.html', {'actors': actors, 'name': name})


class MovieCreateView(CreateView):
    model = Movie
    form_class = MovieForm
    template_name = "studio/movie_form.html"
    success_url = reverse_lazy("movie_list")

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Фильм успешно добавлен."
        )

        return response


class MovieUpdateView(UpdateView):
    model = Movie
    form_class = MovieForm
    template_name = "studio/movie_form.html"
    success_url = reverse_lazy("movie_list")

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Фильм успешно изменён."
        )

        return response


class MovieDeleteView(DeleteView):
    model = Movie
    template_name = "studio/movie_confirm_delete.html"
    success_url = reverse_lazy("movie_list")

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Фильм успешно удалён."
        )

        return response


async def get_movies_async():
    return [movie async for movie in Movie.objects.select_related('director').all()]


async def get_external_data(query):
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get('https://api.tvmaze.com/search/shows', params={'q': query})
            response.raise_for_status()
            return response.json(), None
    except (httpx.HTTPError, ValueError):
        return [], 'Внешний API недоступен'


async def async_movies(request):
    start = time.perf_counter()
    query = request.GET.get('name', 'Sherlock').strip()[:100] or 'Sherlock'
    movies, external, movie_count, actor_count = await asyncio.gather(
        get_movies_async(), get_external_data(query),
        Movie.objects.acount(), Actor.objects.acount(),
    )
    external_data, api_error = external
    return await sync_to_async(render)(request, 'studio/async_movies.html', {
        'movies': movies, 'external_data': external_data[:6],
        'movie_count': movie_count, 'actor_count': actor_count,
        'elapsed': round(time.perf_counter() - start, 3),
        'query': query, 'api_error': api_error,
    })

