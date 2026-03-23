from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('elections/', views.election_list, name='election_list'),
    path('elections/<int:pk>/', views.election_detail, name='election_detail'),
    path('elections/<int:pk>/results/', views.results, name='results'),
    path('api/elections/<int:pk>/results/', views.results_api, name='results_api'),

    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Voter
    path('dashboard/', views.dashboard, name='dashboard'),
    path('elections/<int:pk>/vote/', views.cast_vote, name='cast_vote'),
    path('elections/<int:pk>/confirmation/', views.vote_confirmation, name='vote_confirmation'),
    path('profile/', views.profile, name='profile'),

    # Admin
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/elections/create/', views.create_election, name='create_election'),
    path('admin-panel/elections/<int:pk>/edit/', views.edit_election, name='edit_election'),
    path('admin-panel/elections/<int:pk>/manage/', views.manage_election, name='manage_election'),
    path('admin-panel/elections/<int:pk>/close/', views.close_election, name='close_election'),
    path('admin-panel/elections/<int:election_pk>/candidates/add/', views.add_candidate, name='add_candidate'),
    path('admin-panel/candidates/<int:pk>/delete/', views.delete_candidate, name='delete_candidate'),
    path('admin-panel/audit-logs/', views.audit_logs, name='audit_logs'),
]
