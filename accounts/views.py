from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import login
from .serializers import (
    StudentRegistrationSerializer,
    FacultyRegistrationSerializer,
    StudentLoginSerializer,
    FacultyLoginSerializer,
    StudentProfileSerializer,
    FacultyProfileSerializer
)
from students.models import Student, Faculty


@api_view(['POST'])
@permission_classes([AllowAny])
def student_register(request):
    serializer = StudentRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        student = serializer.save()
        return Response({
            'message': 'Student registered successfully',
            'student_id': student.id,
            'phone': student.user.phone
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def faculty_register(request):
    serializer = FacultyRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        faculty = serializer.save()
        return Response({
            'message': 'Faculty registered successfully',
            'faculty_id': faculty.id,
            'phone': faculty.user.phone
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def student_login(request):
    serializer = StudentLoginSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        student = Student.objects.get(user=user)
        student_serializer = StudentProfileSerializer(student)
        return Response({
            'message': 'Login successful',
            'user': student_serializer.data
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def faculty_login(request):
    serializer = FacultyLoginSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        faculty = Faculty.objects.get(user=user)
        faculty_serializer = FacultyProfileSerializer(faculty)
        return Response({
            'message': 'Login successful',
            'user': faculty_serializer.data
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def student_profile(request):
    try:
        student = Student.objects.get(user=request.user)
        serializer = StudentProfileSerializer(student)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Student.DoesNotExist:
        return Response({'error': 'Student profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def faculty_profile(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
        serializer = FacultyProfileSerializer(faculty)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Faculty.DoesNotExist:
        return Response({'error': 'Faculty profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    from django.contrib.auth import logout
    logout(request)
    return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)
