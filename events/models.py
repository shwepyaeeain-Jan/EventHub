from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.conf import settings


# Custom User Manager
class CustomUserManager(BaseUserManager):

	def create_user(self, email, password=None, **extra_fields):
		if not email:
			raise ValueError("Email is required")

		email = self.normalize_email(email)
		user = self.model(email=email, **extra_fields)
		user.set_password(password)
		user.save(using=self._db)

		return user

	def create_superuser(self, email, password=None, **extra_fields):
		extra_fields.setdefault('is_staff', True)
		extra_fields.setdefault('is_superuser', True)
		extra_fields.setdefault('is_active', True)

		return self.create_user(email, password, **extra_fields)


# Custom User Model
class User(AbstractUser):
	username = None

	email = models.EmailField(unique=True)

	USERNAME_FIELD = 'email'
	REQUIRED_FIELDS = []

	objects = CustomUserManager()

	def __str__(self):
		return self.email


# Category Model
class Category(models.Model):
	name = models.CharField(max_length=100)
	slug = models.SlugField(unique=True)

	def __str__(self):
		return self.name


# Event Model
class Event(models.Model):

	title = models.CharField(max_length=200)

	description = models.TextField()

	category = models.ForeignKey(
		Category,
		on_delete=models.CASCADE,
		related_name='events'
	)

	organizer = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name='organized_events'
	)

	attendees = models.ManyToManyField(
		settings.AUTH_USER_MODEL,
		related_name='registered_events',
		blank=True
	)

	price = models.DecimalField(max_digits=10, decimal_places=2)

	max_capacity = models.PositiveIntegerField()

	is_active = models.BooleanField(default=True)

	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return self.title
