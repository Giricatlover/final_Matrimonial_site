import django_filters
from django.db import models
from .models import Profile

class ProfileFilter(django_filters.FilterSet):
    age_min = django_filters.NumberFilter(field_name="age", lookup_expr="gte")
    age_max = django_filters.NumberFilter(field_name="age", lookup_expr="lte")
    religion = django_filters.CharFilter(field_name="religion", lookup_expr="iexact")
    caste = django_filters.CharFilter(field_name="caste", lookup_expr="iexact")
    location = django_filters.CharFilter(method="filter_location")
    education = django_filters.CharFilter(field_name="education", lookup_expr="icontains")

    class Meta: 
        model = Profile
        fields = []

    def filter_location(self, qs, name, value):
        return qs.filter(models.Q(city__icontains=value)|models.Q(state__icontains=value)|models.Q(country__icontains=value))
