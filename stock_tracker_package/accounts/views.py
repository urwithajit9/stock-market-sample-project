from django.views.generic import TemplateView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect
from rest_framework import viewsets, permissions
from .models import UserPreference
from .serializers import UserSerializer, UserPreferenceSerializer
from django.contrib.auth.models import User

class ProfileView(LoginRequiredMixin, TemplateView):
    """View for displaying and editing user profile"""
    template_name = 'accounts/profile.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'My Profile'
        
        # Get or create user preferences
        preferences, created = UserPreference.objects.get_or_create(
            user=self.request.user,
            defaults={
                'refresh_interval': 30,
                'enable_notifications': True,
                'dark_mode': False
            }
        )
        
        context['preferences'] = preferences
        return context


class CustomLoginView(LoginView):
    """Custom login view"""
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Login'
        return context


class CustomLogoutView(LogoutView):
    """Custom logout view"""
    next_page = reverse_lazy('login')


# API ViewSets
class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for user information"""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Users can only see their own profile
        return User.objects.filter(id=self.request.user.id)
    
    def get_object(self):
        return self.request.user


class UserPreferenceViewSet(viewsets.ModelViewSet):
    """API endpoint for user preferences"""
    serializer_class = UserPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserPreference.objects.filter(user=self.request.user)
    
    def get_object(self):
        # Get or create user preferences
        obj, created = UserPreference.objects.get_or_create(
            user=self.request.user,
            defaults={
                'refresh_interval': 30,
                'enable_notifications': True,
                'dark_mode': False
            }
        )
        return obj
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
