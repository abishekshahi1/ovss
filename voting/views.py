from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count
from django.http import JsonResponse
from .models import Election, Candidate, Vote, VoterProfile, AuditLog
from .forms import RegisterForm, LoginForm, ElectionForm, CandidateForm, VoteForm


def is_admin(user):
    return user.is_staff or user.is_superuser


def get_client_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0]
    return request.META.get('REMOTE_ADDR')


def log_action(action, user=None, description='', request=None):
    ip = get_client_ip(request) if request else None
    AuditLog.objects.create(action=action, user=user, description=description, ip_address=ip)


# ─── Public Views ────────────────────────────────────────────────────────────

def home(request):
    active_elections = Election.objects.filter(status='active').order_by('-start_date')[:6]
    closed_elections = Election.objects.filter(status='closed').order_by('-end_date')[:3]
    stats = {
        'total_elections': Election.objects.count(),
        'active_elections': Election.objects.filter(status='active').count(),
        'total_votes': Vote.objects.count(),
        'total_voters': VoterProfile.objects.count(),
    }
    return render(request, 'voting/home.html', {
        'active_elections': active_elections,
        'closed_elections': closed_elections,
        'stats': stats,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            log_action('USER_REGISTERED', user, f"New user registered: {user.username}", request)
            messages.success(request, f"Welcome, {user.first_name}! Your account has been created.")
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'voting/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            log_action('USER_LOGIN', user, f"User logged in: {user.username}", request)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect(request.GET.get('next', 'dashboard'))
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    return render(request, 'voting/login.html', {'form': form})


@login_required
def logout_view(request):
    log_action('USER_LOGOUT', request.user, f"User logged out: {request.user.username}", request)
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


def election_list(request):
    elections = Election.objects.filter(status__in=['active', 'closed'])
    status_filter = request.GET.get('status', 'all')
    if status_filter != 'all':
        elections = elections.filter(status=status_filter)
    return render(request, 'voting/election_list.html', {
        'elections': elections,
        'status_filter': status_filter,
    })


def election_detail(request, pk):
    election = get_object_or_404(Election, pk=pk)
    candidates = election.candidates.all()
    user_voted = False
    if request.user.is_authenticated:
        token = Vote.generate_token(request.user, election)
        user_voted = Vote.objects.filter(election=election, voter_token=token).exists()
    return render(request, 'voting/election_detail.html', {
        'election': election,
        'candidates': candidates,
        'user_voted': user_voted,
    })


def results(request, pk):
    election = get_object_or_404(Election, pk=pk)
    if not election.is_public_results and not request.user.is_staff:
        messages.error(request, "Results are not public for this election.")
        return redirect('election_detail', pk=pk)
    candidates = election.candidates.order_by('-votes__count') if False else election.candidates.all()
    candidates_data = sorted(
        [{'candidate': c, 'votes': c.vote_count, 'percentage': c.vote_percentage} for c in candidates],
        key=lambda x: x['votes'], reverse=True
    )
    winner = election.get_winner() if election.status == 'closed' else None
    return render(request, 'voting/results.html', {
        'election': election,
        'candidates_data': candidates_data,
        'winner': winner,
    })


# ─── Voter Views ─────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    user = request.user
    voted_elections = []
    available_elections = []

    active_elections = Election.objects.filter(status='active')
    for election in active_elections:
        token = Vote.generate_token(user, election)
        if Vote.objects.filter(election=election, voter_token=token).exists():
            voted_elections.append(election)
        else:
            available_elections.append(election)

    recent_closed = Election.objects.filter(status='closed').order_by('-end_date')[:5]
    return render(request, 'voting/dashboard.html', {
        'available_elections': available_elections,
        'voted_elections': voted_elections,
        'recent_closed': recent_closed,
    })


@login_required
def cast_vote(request, pk):
    election = get_object_or_404(Election, pk=pk)

    if not election.is_active:
        messages.error(request, "This election is not currently active.")
        return redirect('election_detail', pk=pk)

    token = Vote.generate_token(request.user, election)
    if Vote.objects.filter(election=election, voter_token=token).exists():
        messages.warning(request, "You have already voted in this election.")
        return redirect('election_detail', pk=pk)

    if request.method == 'POST':
        form = VoteForm(election, request.POST)
        if form.is_valid():
            candidate = form.cleaned_data['candidate']
            ip = get_client_ip(request)
            import hashlib
            ip_hash = hashlib.sha256(ip.encode()).hexdigest() if ip else ''
            Vote.objects.create(
                election=election,
                candidate=candidate,
                voter_token=token,
                ip_hash=ip_hash,
            )
            log_action('VOTE_CAST', request.user,
                       f"Vote cast in election: {election.title}", request)
            messages.success(request, f"✓ Your vote has been cast successfully in '{election.title}'!")
            return redirect('vote_confirmation', pk=pk)
    else:
        form = VoteForm(election)

    return render(request, 'voting/cast_vote.html', {'election': election, 'form': form})


@login_required
def vote_confirmation(request, pk):
    election = get_object_or_404(Election, pk=pk)
    token = Vote.generate_token(request.user, election)
    vote = get_object_or_404(Vote, election=election, voter_token=token)
    return render(request, 'voting/vote_confirmation.html', {'election': election, 'vote': vote})


@login_required
def profile(request):
    profile, _ = VoterProfile.objects.get_or_create(user=request.user)
    my_votes = Vote.objects.filter(voter_token__startswith='').select_related('election', 'candidate')
    # Get all elections user voted in
    active_tokens = []
    for election in Election.objects.all():
        token = Vote.generate_token(request.user, election)
        if Vote.objects.filter(election=election, voter_token=token).exists():
            active_tokens.append(election.id)
    voted_elections = Election.objects.filter(id__in=active_tokens).order_by('-end_date')
    return render(request, 'voting/profile.html', {
        'voter_profile': profile,
        'voted_elections': voted_elections,
    })


# ─── Admin Views ──────────────────────────────────────────────────────────────

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    elections = Election.objects.all().order_by('-created_at')
    recent_logs = AuditLog.objects.all()[:20]
    stats = {
        'total_elections': Election.objects.count(),
        'active_elections': Election.objects.filter(status='active').count(),
        'closed_elections': Election.objects.filter(status='closed').count(),
        'total_votes': Vote.objects.count(),
        'total_voters': VoterProfile.objects.count(),
    }
    return render(request, 'voting/admin_dashboard.html', {
        'elections': elections,
        'recent_logs': recent_logs,
        'stats': stats,
    })


@login_required
@user_passes_test(is_admin)
def create_election(request):
    if request.method == 'POST':
        form = ElectionForm(request.POST)
        if form.is_valid():
            election = form.save(commit=False)
            election.created_by = request.user
            election.save()
            log_action('ELECTION_CREATED', request.user,
                       f"Election created: {election.title}", request)
            messages.success(request, f"Election '{election.title}' created successfully!")
            return redirect('manage_election', pk=election.pk)
    else:
        form = ElectionForm()
    return render(request, 'voting/election_form.html', {'form': form, 'action': 'Create'})


@login_required
@user_passes_test(is_admin)
def edit_election(request, pk):
    election = get_object_or_404(Election, pk=pk)
    if request.method == 'POST':
        form = ElectionForm(request.POST, instance=election)
        if form.is_valid():
            form.save()
            log_action('ELECTION_UPDATED', request.user,
                       f"Election updated: {election.title}", request)
            messages.success(request, "Election updated successfully!")
            return redirect('manage_election', pk=pk)
    else:
        form = ElectionForm(instance=election)
    return render(request, 'voting/election_form.html', {'form': form, 'action': 'Edit', 'election': election})


@login_required
@user_passes_test(is_admin)
def manage_election(request, pk):
    election = get_object_or_404(Election, pk=pk)
    candidates = election.candidates.all()
    return render(request, 'voting/manage_election.html', {
        'election': election,
        'candidates': candidates,
    })


@login_required
@user_passes_test(is_admin)
def add_candidate(request, election_pk):
    election = get_object_or_404(Election, pk=election_pk)
    if request.method == 'POST':
        form = CandidateForm(request.POST, request.FILES)
        if form.is_valid():
            candidate = form.save(commit=False)
            candidate.election = election
            candidate.save()
            log_action('CANDIDATE_ADDED', request.user,
                       f"Candidate '{candidate.name}' added to '{election.title}'", request)
            messages.success(request, f"Candidate '{candidate.name}' added!")
            return redirect('manage_election', pk=election_pk)
    else:
        form = CandidateForm()
    return render(request, 'voting/candidate_form.html', {'form': form, 'election': election})


@login_required
@user_passes_test(is_admin)
def delete_candidate(request, pk):
    candidate = get_object_or_404(Candidate, pk=pk)
    election_pk = candidate.election.pk
    if request.method == 'POST':
        candidate.delete()
        messages.success(request, "Candidate removed.")
    return redirect('manage_election', pk=election_pk)


@login_required
@user_passes_test(is_admin)
def close_election(request, pk):
    election = get_object_or_404(Election, pk=pk)
    if request.method == 'POST':
        election.status = 'closed'
        election.save()
        log_action('ELECTION_CLOSED', request.user,
                   f"Election closed: {election.title}", request)
        messages.success(request, f"Election '{election.title}' has been closed.")
    return redirect('manage_election', pk=pk)


@login_required
@user_passes_test(is_admin)
def audit_logs(request):
    logs = AuditLog.objects.all()
    return render(request, 'voting/audit_logs.html', {'logs': logs})


# ─── API ─────────────────────────────────────────────────────────────────────

def results_api(request, pk):
    election = get_object_or_404(Election, pk=pk)
    data = {
        'election': election.title,
        'total_votes': election.total_votes,
        'candidates': [
            {'name': c.name, 'party': c.party, 'votes': c.vote_count, 'percentage': c.vote_percentage}
            for c in election.candidates.all()
        ]
    }
    return JsonResponse(data)
