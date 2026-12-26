from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Event


admin.site.register(User)
admin.site.register(Category)
admin.site.register(Event)
