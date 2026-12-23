"""Enumerations for SmartHire Enterprise domain entities and workflows."""

from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    """Primary platform roles."""

    CANDIDATE = "CANDIDATE"
    RECRUITER = "RECRUITER"
    HIRING_MANAGER = "HIRING_MANAGER"
    INTERVIEWER = "INTERVIEWER"
    ADMIN = "ADMIN"
    SUPER_ADMIN = "SUPER_ADMIN"


class AvailabilityStatus(str, Enum):
    """Candidate job availability windows."""

    IMMEDIATE = "IMMEDIATE"
    TWO_WEEKS = "TWO_WEEKS"
    ONE_MONTH = "ONE_MONTH"
    THREE_MONTHS = "THREE_MONTHS"
    PASSIVE = "PASSIVE"
    NOT_LOOKING = "NOT_LOOKING"


class EmploymentType(str, Enum):
    """Supported employment arrangements."""

    FULL_TIME = "FULL_TIME"
    PART_TIME = "PART_TIME"
    CONTRACT = "CONTRACT"
    INTERNSHIP = "INTERNSHIP"
    FREELANCE = "FREELANCE"
    REMOTE = "REMOTE"


class SkillCategory(str, Enum):
    """Classification of skills in the enterprise taxonomy."""

    TECHNICAL = "TECHNICAL"
    FRAMEWORK = "FRAMEWORK"
    CLOUD_DEVOPS = "CLOUD_DEVOPS"
    DATA_AI = "DATA_AI"
    SOFT = "SOFT"
    TOOL = "TOOL"
    DOMAIN = "DOMAIN"
    LANGUAGE = "LANGUAGE"


class ProficiencyLevel(str, Enum):
    """Standardized 5-tier skill proficiency scale."""

    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"
    EXPERT = "EXPERT"
    PRINCIPAL = "PRINCIPAL"

    @property
    def weight(self) -> float:
        """Numeric weight in [0.2, 1.0] for matching calculations."""
        weights = {
            ProficiencyLevel.BEGINNER: 0.25,
            ProficiencyLevel.INTERMEDIATE: 0.50,
            ProficiencyLevel.ADVANCED: 0.75,
            ProficiencyLevel.EXPERT: 0.90,
            ProficiencyLevel.PRINCIPAL: 1.00,
        }
        return weights[self]


class JobStatus(str, Enum):
    """Lifecycle states of a job requisition/posting."""

    DRAFT = "DRAFT"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    PUBLISHED = "PUBLISHED"
    PAUSED = "PAUSED"
    CLOSED = "CLOSED"
    FILLED = "FILLED"
    ARCHIVED = "ARCHIVED"
    FLAGGED = "FLAGGED"


class ApplicationStage(str, Enum):
    """Canonical ATS pipeline stages."""

    APPLIED = "APPLIED"
    SCREENING = "SCREENING"
    ASSESSMENT = "ASSESSMENT"
    PHONE_SCREEN = "PHONE_SCREEN"
    TECHNICAL_INTERVIEW = "TECHNICAL_INTERVIEW"
    ONSITE_PANEL = "ONSITE_PANEL"
    FINAL_REVIEW = "FINAL_REVIEW"
    OFFER_EXTENDED = "OFFER_EXTENDED"
    OFFER_ACCEPTED = "OFFER_ACCEPTED"
    HIRED = "HIRED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"


class InterviewMode(str, Enum):
    """Delivery format for scheduled interviews."""

    VIDEO = "VIDEO"
    PHONE = "PHONE"
    ONSITE = "ONSITE"
    ASYNC_RECORDED = "ASYNC_RECORDED"
    PAIR_PROGRAMMING = "PAIR_PROGRAMMING"


class InterviewStatus(str, Enum):
    """Lifecycle states of an interview session."""

    SCHEDULED = "SCHEDULED"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    RESCHEDULED = "RESCHEDULED"
    NO_SHOW = "NO_SHOW"


class OfferStatus(str, Enum):
    """Lifecycle states of an employment offer."""

    DRAFT = "DRAFT"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    EXTENDED = "EXTENDED"
    NEGOTIATING = "NEGOTIATING"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"


class NotificationType(str, Enum):
    """Categories of user notifications."""

    APPLICATION_RECEIVED = "APPLICATION_RECEIVED"
    STAGE_CHANGED = "STAGE_CHANGED"
    INTERVIEW_SCHEDULED = "INTERVIEW_SCHEDULED"
    INTERVIEW_REMINDER = "INTERVIEW_REMINDER"
    OFFER_EXTENDED = "OFFER_EXTENDED"
    SLA_BREACH = "SLA_BREACH"
    SYSTEM_ALERT = "SYSTEM_ALERT"


class AuditAction(str, Enum):
    """Auditable platform events."""

    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    EXPORT = "EXPORT"
    STAGE_TRANSITION = "STAGE_TRANSITION"
    PERMISSION_CHANGE = "PERMISSION_CHANGE"
    MODERATION = "MODERATION"
    GDPR_ERASURE = "GDPR_ERASURE"


class TenantPlan(str, Enum):
    """Enterprise subscription tiers."""

    FREE = "FREE"
    STARTER = "STARTER"
    GROWTH = "GROWTH"
    ENTERPRISE = "ENTERPRISE"


class ModerationStatus(str, Enum):
    """Content moderation states."""

    CLEAN = "CLEAN"
    PENDING_REVIEW = "PENDING_REVIEW"
    FLAGGED = "FLAGGED"
    REJECTED = "REJECTED"
