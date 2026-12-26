from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsStudentOrReadOnly(BasePermission):

	def has_permission(self, request, view):
		return bool(
			request.user and request.user.is_authenticated
		)

	def has_object_permission(self, request, view, obj):

		# Allow GET, HEAD and OPTIONS requests
		if request.method in SAFE_METHODS:
			return True

		# Only the owner can modify their internship request
		return obj.student.user_id == request.user.id
