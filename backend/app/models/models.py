from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, JSON, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..core.database import Base


class CRMProvider(str, enum.Enum):
    """Supported CRM providers."""
    HUBSPOT = "hubspot"
    SALESFORCE = "salesforce"
    ATTIO = "attio"


class EmailProvider(str, enum.Enum):
    """Supported email providers."""
    GMAIL = "gmail"
    OUTLOOK = "outlook"


class EmailPriority(str, enum.Enum):
    """Email priority levels."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    SPAM = "spam"


class EmailCategory(str, enum.Enum):
    """Email categories."""
    SALES_OPPORTUNITY = "sales_opportunity"
    SUPPORT_REQUEST = "support_request"
    FOLLOW_UP = "follow_up"
    NEWSLETTER = "newsletter"
    SPAM = "spam"
    OTHER = "other"


class Contact(Base):
    """Contact/Prospect from CRM."""
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True)  # ID from CRM
    crm_provider = Column(Enum(CRMProvider))

    # Contact Information
    email = Column(String, index=True)
    first_name = Column(String)
    last_name = Column(String)
    company = Column(String)
    title = Column(String)
    phone = Column(String)

    # Additional Data
    linkedin_url = Column(String)
    twitter_url = Column(String)
    website = Column(String)

    # Enriched Data
    company_info = Column(JSON)  # Company size, industry, revenue, etc.
    social_profiles = Column(JSON)
    recent_news = Column(JSON)

    # Metadata
    raw_data = Column(JSON)  # Full CRM record
    last_synced = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    emails = relationship("Email", back_populates="contact")
    messages = relationship("GeneratedMessage", back_populates="contact")


class Email(Base):
    """Email from inbox."""
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True)  # Message ID from provider
    email_provider = Column(Enum(EmailProvider))

    # Email Details
    sender_email = Column(String, index=True)
    sender_name = Column(String)
    subject = Column(String)
    body_text = Column(Text)
    body_html = Column(Text)
    received_at = Column(DateTime, index=True)

    # AI Analysis
    priority = Column(Enum(EmailPriority))
    category = Column(Enum(EmailCategory))
    sentiment = Column(String)  # positive, negative, neutral
    intent = Column(String)  # What does the sender want?
    key_points = Column(JSON)  # Bullet points of key information
    extracted_data = Column(JSON)  # Contact info, dates, amounts, etc.

    # Scoring
    opportunity_score = Column(Integer)  # 0-100 score for sales opportunity
    urgency_score = Column(Integer)  # 0-100 score for urgency

    # Status
    is_read = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)
    is_replied = Column(Boolean, default=False)

    # Relationships
    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=True)
    contact = relationship("Contact", back_populates="emails")

    # Metadata
    raw_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    analyzed_at = Column(DateTime)


class GeneratedMessage(Base):
    """AI-generated messages/responses."""
    __tablename__ = "generated_messages"

    id = Column(Integer, primary_key=True, index=True)

    # Target
    contact_id = Column(Integer, ForeignKey("contacts.id"))
    contact = relationship("Contact", back_populates="messages")

    # Message Content
    subject = Column(String)
    body = Column(Text)
    message_type = Column(String)  # outreach, follow_up, response, etc.
    tone = Column(String)  # professional, casual, friendly, etc.

    # Context
    context_data = Column(JSON)  # Data used to generate the message
    prompt_used = Column(Text)  # The prompt sent to LLM
    llm_provider = Column(String)  # openai or anthropic

    # Status
    is_sent = Column(Boolean, default=False)
    sent_at = Column(DateTime)

    # User Feedback
    was_edited = Column(Boolean, default=False)
    user_rating = Column(Integer)  # 1-5 star rating

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)


class AgentActivity(Base):
    """Track agent activity and orchestration."""
    __tablename__ = "agent_activities"

    id = Column(Integer, primary_key=True, index=True)

    # Agent Info
    agent_name = Column(String, index=True)  # orchestrator, crm, email, research, message
    agent_task = Column(String)  # What task was performed

    # Execution
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    status = Column(String)  # running, completed, failed

    # Data
    input_data = Column(JSON)
    output_data = Column(JSON)
    error_message = Column(Text)

    # Tokens & Cost (for LLM calls)
    tokens_used = Column(Integer)
    estimated_cost = Column(String)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)


class Integration(Base):
    """Track CRM and Email integration status."""
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True, index=True)

    # Integration Info
    provider_type = Column(String)  # crm or email
    provider_name = Column(String)  # hubspot, salesforce, gmail, etc.

    # OAuth Tokens
    access_token = Column(Text)
    refresh_token = Column(Text)
    token_expires_at = Column(DateTime)

    # Status
    is_active = Column(Boolean, default=True)
    last_sync_at = Column(DateTime)
    sync_status = Column(String)  # success, failed, in_progress
    sync_error = Column(Text)

    # Stats
    total_records_synced = Column(Integer, default=0)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
