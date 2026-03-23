from django.contrib import admin
from .models import Election, Candidate, Vote, VoterProfile, AuditLog


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ['title', 'status', 'start_date', 'end_date', 'total_votes']
    list_filter = ['status']
    search_fields = ['title']


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['name', 'party', 'election', 'vote_count']
    list_filter = ['election']


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ['election', 'candidate', 'timestamp']
    list_filter = ['election']


@admin.register(VoterProfile)
class VoterProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'voter_id', 'is_verified']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['action', 'user', 'timestamp', 'ip_address']
    list_filter = ['action']
    readonly_fields = ['checksum']
