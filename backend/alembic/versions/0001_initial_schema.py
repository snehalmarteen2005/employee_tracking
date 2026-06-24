"""initial schema

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-06-17 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create extensions (pgcrypto/jsonb vector optional)
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")

    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(255), nullable=False),
        sa.Column('role', sa.String(20), server_default='viewer'),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
    )

    op.create_table(
        'employees',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('employee_code', sa.String(50), nullable=False, unique=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('department', sa.String(100)),
        sa.Column('designation', sa.String(100)),
        sa.Column('profile_image_path', sa.String(500)),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true')),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
    )

    op.create_table(
        'employee_faces',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('employee_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('face_image_path', sa.String(500)),
        sa.Column('embedding_vector', postgresql.JSONB),
        sa.Column('confidence_score', sa.Float(), server_default='0.0'),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
    )

    op.create_table(
        'videos',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('uploaded_by', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('filename', sa.String(255), nullable=False),
        sa.Column('file_path', sa.String(500), nullable=False),
        sa.Column('status', sa.String(20), server_default='uploaded'),
        sa.Column('duration_seconds', sa.Float()),
        sa.Column('frame_count', sa.Integer()),
        sa.Column('video_metadata', postgresql.JSONB, server_default=sa.text("'{}'::jsonb")),
        sa.Column('uploaded_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
        sa.Column('processed_at', sa.TIMESTAMP()),
    )

    op.create_table(
        'video_jobs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('video_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('videos.id', ondelete='CASCADE'), nullable=False),
        sa.Column('stage', sa.String(30), nullable=False),
        sa.Column('status', sa.String(20), server_default='pending'),
        sa.Column('progress', postgresql.JSONB, server_default=sa.text("'{}'::jsonb")),
        sa.Column('error_message', sa.Text()),
        sa.Column('started_at', sa.TIMESTAMP()),
        sa.Column('completed_at', sa.TIMESTAMP()),
    )

    op.create_table(
        'tracking_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('video_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('videos.id', ondelete='CASCADE'), nullable=False),
        sa.Column('employee_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('employees.id')), 
        sa.Column('track_id', sa.Integer(), nullable=False),
        sa.Column('frame_number', sa.Integer(), nullable=False),
        sa.Column('frame_timestamp', sa.TIMESTAMP()),
        sa.Column('bounding_box', postgresql.JSONB, nullable=False),
        sa.Column('zone', sa.String(50)),
        sa.Column('confidence', sa.Float(), server_default='0.0'),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
    )

    op.create_table(
        'attendance_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('employee_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('video_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('videos.id')),
        sa.Column('attendance_date', sa.Date(), nullable=False),
        sa.Column('first_seen_at', sa.TIMESTAMP()),
        sa.Column('last_seen_at', sa.TIMESTAMP()),
        sa.Column('total_minutes_present', sa.Integer(), server_default='0'),
        sa.Column('break_duration_minutes', sa.Integer(), server_default='0'),
        sa.Column('status', sa.String(20), server_default='present'),
        sa.Column('timeline', postgresql.JSONB, server_default=sa.text("'[]'::jsonb")),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
    )

    op.create_table(
        'employee_timeline',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('employee_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('video_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('videos.id')),
        sa.Column('event_type', sa.String(30), nullable=False),
        sa.Column('event_time', sa.TIMESTAMP(), nullable=False),
        sa.Column('zone', sa.String(100)),
        sa.Column('metadata', postgresql.JSONB, server_default=sa.text("'{}'::jsonb")),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
    )

    op.create_table(
        'reports',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('report_type', sa.String(30), nullable=False),
        sa.Column('generated_by', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('generated_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
        sa.Column('period_start', sa.Date()),
        sa.Column('period_end', sa.Date()),
        sa.Column('file_path', sa.String(500)),
        sa.Column('summary', postgresql.JSONB, server_default=sa.text("'{}'::jsonb")),
        sa.Column('status', sa.String(20), server_default='ready'),
    )

    op.create_table(
        'audit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('actor_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('entity_type', sa.String(100)),
        sa.Column('entity_id', postgresql.UUID(as_uuid=True)),
        sa.Column('metadata', postgresql.JSONB, server_default=sa.text("'{}'::jsonb")),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()')),
    )


def downgrade():
    op.drop_table('audit_logs')
    op.drop_table('reports')
    op.drop_table('employee_timeline')
    op.drop_table('attendance_records')
    op.drop_table('tracking_logs')
    op.drop_table('video_jobs')
    op.drop_table('videos')
    op.drop_table('employee_faces')
    op.drop_table('employees')
    op.drop_table('users')
