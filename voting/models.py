from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import hashlib
import uuid


class Election(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('closed', 'Closed'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_elections')
    created_at = models.DateTimeField(auto_now_add=True)
    is_public_results = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def is_active(self):
        now = timezone.now()
        return self.status == 'active' and self.start_date <= now <= self.end_date

    @property
    def total_votes(self):
        return Vote.objects.filter(election=self).count()

    def get_winner(self):
        candidates = self.candidates.all()
        if not candidates:
            return None
        return max(candidates, key=lambda c: c.vote_count)


class Candidate(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='candidates')
    name = models.CharField(max_length=100)
    party = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to='candidates/', blank=True, null=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['position', 'name']

    def __str__(self):
        return f"{self.name} ({self.election.title})"

    @property
    def vote_count(self):
        return self.votes.count()

    @property
    def vote_percentage(self):
        total = self.election.total_votes
        if total == 0:
            return 0
        return round((self.vote_count / total) * 100, 1)


class Vote(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='votes')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='votes')
    voter_token = models.CharField(max_length=64)   # anonymized hash
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_hash = models.CharField(max_length=64, blank=True)

    class Meta:
        unique_together = ('election', 'voter_token')

    def __str__(self):
        return f"Vote in {self.election.title} at {self.timestamp}"

    @staticmethod
    def generate_token(user, election):
        raw = f"{user.id}-{election.id}-{user.username}"
        return hashlib.sha256(raw.encode()).hexdigest()


class VoterProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='voter_profile')
    voter_id = models.CharField(max_length=20, unique=True, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    totp_secret = models.CharField(max_length=32, blank=True)
    profile_photo = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    def save(self, *args, **kwargs):
        if not self.voter_id:
            self.voter_id = f"VOT-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('VOTE_CAST', 'Vote Cast'),
        ('ELECTION_CREATED', 'Election Created'),
        ('ELECTION_UPDATED', 'Election Updated'),
        ('ELECTION_CLOSED', 'Election Closed'),
        ('USER_REGISTERED', 'User Registered'),
        ('USER_LOGIN', 'User Login'),
        ('USER_LOGOUT', 'User Logout'),
        ('CANDIDATE_ADDED', 'Candidate Added'),
    ]
    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    checksum = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.action}] {self.timestamp}"

    def save(self, *args, **kwargs):
        raw = f"{self.action}{self.user_id}{self.description}{self.timestamp}"
        self.checksum = hashlib.sha256(raw.encode()).hexdigest()
        super().save(*args, **kwargs)
