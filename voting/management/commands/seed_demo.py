"""
Management command to seed the database with demo elections and candidates.
Usage: python manage.py seed_demo

Votes are cast only for users who self-registered via /register
(they have a VoterProfile and are not staff/superuser).
No demo voter accounts are created.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from voting.models import Election, Candidate, Vote, VoterProfile, AuditLog
import random


class Command(BaseCommand):
    help = 'Seeds demo elections and candidates, then votes for all self-registered users.'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding demo data...\n')

        # ── Ensure admin user exists ──
        admin, created = User.objects.get_or_create(username='admin')
        if created:
            admin.set_password('admin123')
            admin.is_staff = True
            admin.is_superuser = True
            admin.first_name = 'Admin'
            admin.last_name = 'User'
            admin.email = 'admin@ovs.local'
            admin.save()
            self.stdout.write('  ✓ Admin user created: admin / admin123')
        else:
            self.stdout.write('  ✓ Admin user already exists')

        # ── Find all self-registered voters ──
        # RegisterForm always creates a VoterProfile on save.
        # Staff/superusers are excluded — they are created manually, not via /register.
        registered_voter_ids = VoterProfile.objects.values_list('user_id', flat=True)
        voters = list(
            User.objects.filter(
                id__in=registered_voter_ids,
                is_staff=False,
                is_superuser=False,
            )
        )

        if voters:
            self.stdout.write(f'  ✓ Found {len(voters)} self-registered voter(s) — votes will be seeded for all of them')
        else:
            self.stdout.write('  ℹ No self-registered voters found yet. Register accounts via /register first, then re-run this command to seed their votes.')

        now = timezone.now()

        # ── Active Election ──
        election1, _ = Election.objects.get_or_create(
            title='Student Union President 2026',
            defaults={
                'description': 'Annual election for the Student Union President of BSC.CSIT department. All enrolled students are eligible to vote.',
                'start_date': now - timedelta(hours=2),
                'end_date': now + timedelta(days=3),
                'status': 'active',
                'created_by': admin,
                'is_public_results': True,
            }
        )
        c1_data = [
            ('Anita Sharma', 'Progressive Students Front', 'Dedicated to improving campus facilities and student welfare.'),
            ('Bikash Pokharel', 'National Students Alliance', 'Committed to academic excellence and career development.'),
            ('Sunita Tamang', 'Independent', 'Focused on transparency and student representation.'),
        ]
        candidates1 = []
        for i, (name, party, bio) in enumerate(c1_data, 1):
            c, _ = Candidate.objects.get_or_create(
                election=election1, name=name,
                defaults={'party': party, 'bio': bio, 'position': i}
            )
            candidates1.append(c)

        vote_weights = [0.45, 0.35, 0.20]
        votes_cast = 0
        for voter in voters:
            token = Vote.generate_token(voter, election1)
            if not Vote.objects.filter(election=election1, voter_token=token).exists():
                chosen = random.choices(candidates1, weights=vote_weights)[0]
                Vote.objects.create(election=election1, candidate=chosen, voter_token=token)
                votes_cast += 1
        self.stdout.write(f'  ✓ Active election: "{election1.title}" ({election1.total_votes} total votes, {votes_cast} new)')

        # ── Closed Election ──
        election2, _ = Election.objects.get_or_create(
            title='Best Department Project Award 2025',
            defaults={
                'description': 'Vote for the best final year project from the shortlisted nominees.',
                'start_date': now - timedelta(days=30),
                'end_date': now - timedelta(days=7),
                'status': 'closed',
                'created_by': admin,
                'is_public_results': True,
            }
        )
        c2_data = [
            ('Smart Irrigation System', 'Group A', 'IoT-based automated irrigation using soil moisture sensors.'),
            ('Online Voting System', 'Group B', 'Secure web-based e-voting platform with end-to-end encryption.'),
            ('Hospital Management System', 'Group C', 'Full-stack hospital management with patient records and billing.'),
            ('AI Chatbot for Education', 'Group D', 'NLP-powered educational assistant for BSC.CSIT students.'),
        ]
        candidates2 = []
        for i, (name, party, bio) in enumerate(c2_data, 1):
            c, _ = Candidate.objects.get_or_create(
                election=election2, name=name,
                defaults={'party': party, 'bio': bio, 'position': i}
            )
            candidates2.append(c)

        vote_weights2 = [0.20, 0.40, 0.25, 0.15]
        votes_cast2 = 0
        for voter in voters:
            token = Vote.generate_token(voter, election2)
            if not Vote.objects.filter(election=election2, voter_token=token).exists():
                chosen = random.choices(candidates2, weights=vote_weights2)[0]
                Vote.objects.create(election=election2, candidate=chosen, voter_token=token)
                votes_cast2 += 1
        self.stdout.write(f'  ✓ Closed election: "{election2.title}" ({election2.total_votes} total votes, {votes_cast2} new)')

        # ── Draft Election ──
        election3, _ = Election.objects.get_or_create(
            title='Sports Captain Election 2026',
            defaults={
                'description': 'Upcoming election for the sports captain position.',
                'start_date': now + timedelta(days=5),
                'end_date': now + timedelta(days=12),
                'status': 'draft',
                'created_by': admin,
                'is_public_results': True,
            }
        )
        Candidate.objects.get_or_create(
            election=election3, name='Rajan Lama',
            defaults={'party': 'Football Team', 'bio': 'Captain of the college football team.', 'position': 1}
        )
        Candidate.objects.get_or_create(
            election=election3, name='Priya Magar',
            defaults={'party': 'Cricket Team', 'bio': 'State-level cricket player.', 'position': 2}
        )
        self.stdout.write(f'  ✓ Draft election: "{election3.title}" (voting not yet open)')

        # ── Audit Log ──
        AuditLog.objects.get_or_create(
            action='ELECTION_CREATED',
            description='Demo data seeded successfully.',
            defaults={'user': admin}
        )

        self.stdout.write(self.style.SUCCESS('\n✅ Done!\n'))
        self.stdout.write('   Admin login → username: admin / password: admin123')
        self.stdout.write(f'   Votes seeded for {len(voters)} self-registered voter(s)')
        self.stdout.write('   Tip: run this command again after new users register to seed their votes.\n')
