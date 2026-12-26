from rest_framework import serializers
from .models import User, Category, Event


class UserSerializer(serializers.ModelSerializer):
	class Meta:
		model = User
		fields = ['id', 'email']


class CategorySerializer(serializers.ModelSerializer):
	class Meta:
		model = Category
		fields = '__all__'


class EventSerializer(serializers.ModelSerializer):
	class Meta:
		model = Event
		fields = '__all__'
