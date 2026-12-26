from rest_framework import serializers
from django.contrib.auth import get_user_model

from .models import StudentProfile, InternshipRequest

User = get_user_model()


class StudentProfileSerializer(serializers.ModelSerializer):
	full_name = serializers.CharField(
		source='user.get_full_name',
		read_only=True
	)

	email = serializers.EmailField(
		source='user.email',
		read_only=True
	)

	user = serializers.PrimaryKeyRelatedField(
		queryset=User.objects.all(),
		write_only=True,
		required=False
	)

	class Meta:
		model = StudentProfile
		fields = [
			'id',
			'user',
			'student_id',
			'full_name',
			'email',
			'gpa',
			'major'
		]

	def validate_gpa(self, value):
		if value < 2.00:
			raise serializers.ValidationError(
				"GPA must be at least 2.00 to apply for an internship."
			)
		return value


class InternshipRequestSerializer(serializers.ModelSerializer):
	student = serializers.PrimaryKeyRelatedField(
		queryset=StudentProfile.objects.all(),
		required=False
	)

	student_detail = StudentProfileSerializer(
		write_only=True,
		required=False
	)

	class Meta:
		model = InternshipRequest
		fields = [
			'id',
			'student',
			'student_detail',
			'company_name',
			'position',
			'start_date',
			'end_date',
			'status',
			'created_at'
		]

		read_only_fields = ['status', 'created_at']

	def validate(self, data):
		start_date = data.get(
			'start_date',
			getattr(self.instance, 'start_date', None)
		)

		end_date = data.get(
			'end_date',
			getattr(self.instance, 'end_date', None)
		)

		if start_date and end_date and end_date <= start_date:
			raise serializers.ValidationError({
				'end_date': 'End date must be strictly after the start date.'
			})

		if 'student' in data and 'student_detail' in data:
			raise serializers.ValidationError({
				'student_detail': 'Provide either student or student_detail, not both.'
			})

		return data

	def create(self, validated_data):
		student_data = validated_data.pop('student_detail', None)

		if student_data:
			user = student_data.pop('user', None)

			if user is None:
				raise serializers.ValidationError({
					'student_detail': 'User ID is required.'
				})

			profile, created = StudentProfile.objects.get_or_create(
				user=user,
				defaults=student_data
			)

			if not created:
				for attr, value in student_data.items():
					setattr(profile, attr, value)

				profile.save()

			validated_data['student'] = profile

		if 'student' not in validated_data:
			raise serializers.ValidationError({
				'student': 'This field is required. Provide a student ID or student_detail.'
			})

		return InternshipRequest.objects.create(**validated_data)

	def update(self, instance, validated_data):
		student_data = validated_data.pop('student_detail', None)

		if student_data:
			user = student_data.pop('user', None)
			profile = instance.student

			if user and user != profile.user:
				raise serializers.ValidationError({
					'student_detail': 'You cannot change the profile owner.'
				})

			for attr, value in student_data.items():
				setattr(profile, attr, value)

			profile.save()

		for attr, value in validated_data.items():
			setattr(instance, attr, value)

		instance.save()
		return instance

	def to_representation(self, instance):
		representation = super().to_representation(instance)

		representation['student_detail'] = StudentProfileSerializer(
			instance.student,
			context=self.context
		).data

		return representation
