"""initial schema

Revision ID: d157ffa85b64
Revises: 
Create Date: 2026-10-14 23:07:41.047361

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'd157ffa85b64'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table('schemes',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('slug', sa.String(length=120), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('short_description', sa.Text(), nullable=False),
    sa.Column('detailed_benefits', sa.Text(), nullable=True),
    sa.Column('category', sa.String(length=60), nullable=False),
    sa.Column('department', sa.String(length=255), nullable=True),
    sa.Column('level', sa.String(length=20), nullable=False),
    sa.Column('applicable_states', postgresql.ARRAY(sa.String()), server_default=sa.text("'{}'"), nullable=False),
    sa.Column('eligibility_text', sa.Text(), nullable=True),
    sa.Column('application_procedure', sa.Text(), nullable=True),
    sa.Column('application_url', sa.String(length=500), nullable=True),
    sa.Column('info_url', sa.String(length=500), nullable=True),
    sa.Column('last_verified_date', sa.Date(), nullable=True),
    sa.Column('data_source', sa.String(length=255), nullable=True),
    sa.Column('verification_status', sa.String(length=20), server_default='unverified', nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
    sa.Column('embedding', pgvector.sqlalchemy.vector.VECTOR(dim=384), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("level IN ('central', 'state')", name='ck_schemes_level'),
    sa.CheckConstraint("verification_status IN ('verified', 'unverified', 'sample')", name='ck_schemes_verification_status'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_schemes_category'), 'schemes', ['category'], unique=False)
    op.create_index(op.f('ix_schemes_level'), 'schemes', ['level'], unique=False)
    op.create_index(op.f('ix_schemes_name'), 'schemes', ['name'], unique=False)
    op.create_index(op.f('ix_schemes_slug'), 'schemes', ['slug'], unique=True)
    op.create_index(op.f('ix_schemes_verification_status'), 'schemes', ['verification_status'], unique=False)
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('hashed_password', sa.String(length=255), nullable=False),
    sa.Column('full_name', sa.String(length=120), nullable=False),
    sa.Column('role', sa.String(length=20), server_default='user', nullable=False),
    sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("role IN ('user', 'admin')", name='ck_users_role'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_table('application_tracking',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('scheme_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.String(length=30), server_default='interested', nullable=False),
    sa.Column('notes', sa.Text(), nullable=True),
    sa.Column('applied_on', sa.Date(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("status IN ('interested', 'preparing_documents', 'applied', 'approved', 'rejected')", name='ck_tracking_status'),
    sa.ForeignKeyConstraint(['scheme_id'], ['schemes.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('user_id', 'scheme_id', name='uq_tracking_user_scheme')
    )
    op.create_index(op.f('ix_application_tracking_scheme_id'), 'application_tracking', ['scheme_id'], unique=False)
    op.create_index(op.f('ix_application_tracking_user_id'), 'application_tracking', ['user_id'], unique=False)
    op.create_table('citizen_profiles',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('date_of_birth', sa.Date(), nullable=True),
    sa.Column('gender', sa.String(length=30), nullable=True),
    sa.Column('state', sa.String(length=80), nullable=True),
    sa.Column('district', sa.String(length=80), nullable=True),
    sa.Column('income_range', sa.String(length=40), nullable=True),
    sa.Column('education_level', sa.String(length=60), nullable=True),
    sa.Column('occupation_status', sa.String(length=60), nullable=True),
    sa.Column('is_student', sa.Boolean(), nullable=True),
    sa.Column('household_size', sa.Integer(), nullable=True),
    sa.Column('social_category', sa.String(length=40), nullable=True),
    sa.Column('has_disability', sa.Boolean(), nullable=True),
    sa.Column('household_circumstances', postgresql.ARRAY(sa.String()), server_default=sa.text("'{}'"), nullable=False),
    sa.Column('interests', postgresql.ARRAY(sa.String()), server_default=sa.text("'{}'"), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_citizen_profiles_state'), 'citizen_profiles', ['state'], unique=False)
    op.create_index(op.f('ix_citizen_profiles_user_id'), 'citizen_profiles', ['user_id'], unique=True)
    op.create_table('eligibility_rules',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('scheme_id', sa.Integer(), nullable=False),
    sa.Column('field', sa.String(length=60), nullable=False),
    sa.Column('operator', sa.String(length=10), nullable=False),
    sa.Column('value', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
    sa.Column('description', sa.String(length=255), nullable=False),
    sa.Column('is_mandatory', sa.Boolean(), server_default='true', nullable=False),
    sa.CheckConstraint("operator IN ('eq', 'neq', 'gte', 'lte', 'in', 'not_in')", name='ck_eligibility_rules_operator'),
    sa.ForeignKeyConstraint(['scheme_id'], ['schemes.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_eligibility_rules_scheme_id'), 'eligibility_rules', ['scheme_id'], unique=False)
    op.create_table('saved_schemes',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('scheme_id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['scheme_id'], ['schemes.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('user_id', 'scheme_id', name='uq_saved_user_scheme')
    )
    op.create_index(op.f('ix_saved_schemes_scheme_id'), 'saved_schemes', ['scheme_id'], unique=False)
    op.create_index(op.f('ix_saved_schemes_user_id'), 'saved_schemes', ['user_id'], unique=False)
    op.create_table('scheme_documents',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('scheme_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=200), nullable=False),
    sa.Column('description', sa.String(length=500), nullable=True),
    sa.Column('is_mandatory', sa.Boolean(), server_default='true', nullable=False),
    sa.ForeignKeyConstraint(['scheme_id'], ['schemes.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_scheme_documents_scheme_id'), 'scheme_documents', ['scheme_id'], unique=False)
    op.create_table('scheme_sources',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('scheme_id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=255), nullable=False),
    sa.Column('url', sa.String(length=500), nullable=False),
    sa.Column('source_type', sa.String(length=40), nullable=True),
    sa.Column('retrieved_on', sa.Date(), nullable=True),
    sa.ForeignKeyConstraint(['scheme_id'], ['schemes.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_scheme_sources_scheme_id'), 'scheme_sources', ['scheme_id'], unique=False)
    op.create_index('ix_scheme_sources_scheme_url', 'scheme_sources', ['scheme_id', 'url'], unique=True)


def downgrade() -> None:
    op.drop_index('ix_scheme_sources_scheme_url', table_name='scheme_sources')
    op.drop_index(op.f('ix_scheme_sources_scheme_id'), table_name='scheme_sources')
    op.drop_table('scheme_sources')
    op.drop_index(op.f('ix_scheme_documents_scheme_id'), table_name='scheme_documents')
    op.drop_table('scheme_documents')
    op.drop_index(op.f('ix_saved_schemes_user_id'), table_name='saved_schemes')
    op.drop_index(op.f('ix_saved_schemes_scheme_id'), table_name='saved_schemes')
    op.drop_table('saved_schemes')
    op.drop_index(op.f('ix_eligibility_rules_scheme_id'), table_name='eligibility_rules')
    op.drop_table('eligibility_rules')
    op.drop_index(op.f('ix_citizen_profiles_user_id'), table_name='citizen_profiles')
    op.drop_index(op.f('ix_citizen_profiles_state'), table_name='citizen_profiles')
    op.drop_table('citizen_profiles')
    op.drop_index(op.f('ix_application_tracking_user_id'), table_name='application_tracking')
    op.drop_index(op.f('ix_application_tracking_scheme_id'), table_name='application_tracking')
    op.drop_table('application_tracking')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
    op.drop_index(op.f('ix_schemes_verification_status'), table_name='schemes')
    op.drop_index(op.f('ix_schemes_slug'), table_name='schemes')
    op.drop_index(op.f('ix_schemes_name'), table_name='schemes')
    op.drop_index(op.f('ix_schemes_level'), table_name='schemes')
    op.drop_index(op.f('ix_schemes_category'), table_name='schemes')
    op.drop_table('schemes')