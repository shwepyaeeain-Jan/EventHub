from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend

from .models import StudentProfile, InternshipRequest
from .serializers import (
    StudentProfileSerializer,
    InternshipRequestSerializer
)
from .permissions import IsStudentOrReadOnly


class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.select_related('user').all()
    serializer_class = StudentProfileSerializer


class InternshipRequestViewSet(viewsets.ModelViewSet):
    queryset = InternshipRequest.objects.select_related(
        'student__user'
    ).all()

    serializer_class = InternshipRequestSerializer

    # Custom permission
    permission_classes = [IsStudentOrReadOnly]

    # Search and Filter
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter
    ]

    filterset_fields = ['status']
    search_fields = ['company_name']

    # Allow students to create only their own requests
    def perform_create(self, serializer):
        profile = StudentProfile.objects.filter(
            user=self.request.user
        ).first()

        if profile is None:
            raise PermissionDenied(
                "You need a student profile to create an internship request."
            )

        nested_data = self.request.data.get('student_detail')

        if nested_data:
            submitted_user = nested_data.get('user')

            if str(submitted_user) != str(self.request.user.id):
                raise PermissionDenied(
                    "You can only create requests for your own profile."
                )

        serializer.save(student=profile)

    # Approve internship request
    @action(detail=True, methods=['post'], url_path='approve')
    def approve_request(self, request, pk=None):
        internship_req = self.get_object()
        internship_req.status = 'APPROVED'
        internship_req.save()

        return Response(
            {
                'message': 'Internship request successfully approved.',
                'data': self.get_serializer(internship_req).data
            },
            status=status.HTTP_200_OK
        )

    # Reject internship request
    @action(detail=True, methods=['post'], url_path='reject')
    def reject_request(self, request, pk=None):
        internship_req = self.get_object()
        internship_req.status = 'REJECTED'
        internship_req.save()

        return Response(
            {
                'message': 'Internship request successfully rejected.',
                'data': self.get_serializer(internship_req).data
            },
            status=status.HTTP_200_OK
        )