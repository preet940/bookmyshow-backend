from datetime import timedelta

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from rest_framework.test import APIClient

from apps.movies.models import Movie
from apps.shows.models import Show
from apps.theatres.models import City, Screen, Seat, Theatre


@pytest.fixture
def many_shows(db):
    city = City.objects.create(name="Testville")
    theatre = Theatre.objects.create(city=city, name="T", address="x")
    screen = Screen.objects.create(theatre=theatre, name="S1")
    Seat.objects.bulk_create([Seat(screen=screen, row="A", number=n) for n in range(1, 4)])
    movie = Movie.objects.create(
        title="M", language="en", genre="Drama",
        duration_minutes=100, release_date=timezone.now().date(),
    )
    base = timezone.now() + timedelta(days=1)
    for i in range(8):  # 8 shows
        start = base + timedelta(hours=3 * i)
        Show.objects.create(
            movie=movie, screen=screen, start_time=start,
            end_time=start + timedelta(hours=2),
            price_regular=100, price_premium=200, price_recliner=300,
        )


def count_queries(url):
    with CaptureQueriesContext(connection) as ctx:
        resp = APIClient().get(url)
    assert resp.status_code == 200
    return len(ctx)


def test_show_list_query_count(many_shows):
    n = count_queries("/api/shows/")
    print(f"\nshow list with 8 shows: {n} queries")
    assert n <= 4  # count + page query, independent of number of shows