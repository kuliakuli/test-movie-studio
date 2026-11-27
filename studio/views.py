import asyncio
import time
import httpx
from asgiref.sync import sync_to_async
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import Director, Actor, Movie, Role
from .forms import MovieForm


def home(request):
    return render(request, 'studio/home.html', {
        'directors': Director.objects.all(), 'actors': Actor.objects.all(),
        'movies': Movie.objects.select_related('director').all(),
        'roles': Role.objects.select_related('movie', 'actor').all(),
    })


def movie_list(request):
    return render(request, 'studio/movie_list.html', {'movies': Movie.objects.select_related('director').all()})


def movie_detail(request, pk):
    movie = get_object_or_404(Movie.objects.select_related('director'), pk=pk)
    return render(request, 'studio/movie_detail.html', {'movie': movie, 'roles': Role.objects.filter(movie=movie).select_related('actor')})


def actor_search(request):
    name = request.GET.get('name', '').strip()
    actors = Actor.objects.all()
    if name:
        actors = actors.filter(Q(full_name__icontains=name))
    return render(request, 'studio/actor_search.html', {'actors': actors, 'name': name})


def movie_create(request):
    if request.method == 'POST':
        form = MovieForm(request.POST)
        if form.is_valid():
            movie = form.save()
            return redirect('movie_detail', pk=movie.pk)
    else:
        form = MovieForm()
    return render(request, 'studio/movie_form.html', {'form': form})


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
