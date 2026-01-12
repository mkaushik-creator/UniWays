from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User
from students.models import Student, Faculty


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'phone', 'email', 'full_name')
        read_only_fields = ('id',)


class StudentRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True, min_length=6)
    full_name = serializers.CharField(max_length=255)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=17)

    class Meta:
        model = Student
        fields = ('phone', 'email', 'full_name', 'password', 'confirm_password', 
                  'student_id', 'department', 'year_of_study', 'address', 'cgpa')

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        confirm_password = validated_data.pop('confirm_password')
        phone = validated_data.pop('phone')
        email = validated_data.pop('email', '')
        full_name = validated_data.pop('full_name')
        
        user = User.objects.create_user(
            phone=phone,
            email=email,
            full_name=full_name,
            password=password
        )
        
        student = Student.objects.create(
            user=user,
            student_id=validated_data.get('student_id', ''),
            department=validated_data.get('department', ''),
            year_of_study=validated_data.get('year_of_study', '1st Year'),
            phone=validated_data.get('phone', ''),
            address=validated_data.get('address', ''),
            cgpa=validated_data.get('cgpa', 0.00)
        )
        return student


class FacultyRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True, min_length=6)
    full_name = serializers.CharField(max_length=255)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=17)

    class Meta:
        model = Faculty
        fields = ('phone', 'email', 'full_name', 'password', 'confirm_password',
                  'faculty_id', 'department', 'phone', 'office_room')

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        confirm_password = validated_data.pop('confirm_password')
        phone = validated_data.pop('phone')
        email = validated_data.pop('email', '')
        full_name = validated_data.pop('full_name')
        
        user = User.objects.create_user(
            phone=phone,
            email=email,
            full_name=full_name,
            password=password
        )
        
        faculty = Faculty.objects.create(
            user=user,
            faculty_id=validated_data.get('faculty_id', ''),
            department=validated_data.get('department', ''),
            phone=validated_data.get('phone', ''),
            office_room=validated_data.get('office_room', '')
        )
        return faculty


class StudentLoginSerializer(serializers.Serializer):
    phone = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        phone = attrs.get('phone')
        password = attrs.get('password')

        if phone and password:
            user = authenticate(request=self.context.get('request'), username=phone, password=password)
            if not user:
                raise serializers.ValidationError('Invalid phone number or password.')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            if not hasattr(user, 'student'):
                raise serializers.ValidationError('This account is not registered as a student.')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include "phone" and "password".')
        return attrs


class FacultyLoginSerializer(serializers.Serializer):
    phone = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        phone = attrs.get('phone')
        password = attrs.get('password')

        if phone and password:
            user = authenticate(request=self.context.get('request'), username=phone, password=password)
            if not user:
                raise serializers.ValidationError('Invalid phone number or password.')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            if not hasattr(user, 'faculty'):
                raise serializers.ValidationError('This account is not registered as a faculty.')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include "phone" and "password".')
        return attrs


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Student
        fields = ('id', 'user', 'student_id', 'department', 'year_of_study',
                  'phone', 'address', 'cgpa', 'profile_picture', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class FacultyProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Faculty
        fields = ('id', 'user', 'faculty_id', 'department', 'phone', 'office_room',
                  'profile_picture', 'created_at')
        read_only_fields = ('id', 'created_at')

