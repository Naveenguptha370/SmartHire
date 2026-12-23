"""Multi-tenant workspace management, domain verification, and SSO/IP configuration."""

from __future__ import annotations

import ipaddress
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timezone

from smarthire_enterprise.core.exceptions import ConflictError, NotFoundError, ValidationError
from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.models.enums import TenantPlan


@dataclass
class TenantWorkspace:
    """Isolated enterprise organization workspace."""

    name: str
    slug: str
    plan: TenantPlan = TenantPlan.STARTER
    id: str = field(default_factory=lambda: generate_id("tnt"))
    primary_domain: str = ""
    domain_verification_token: str = field(default_factory=lambda: f"smarthire-verify={secrets.token_hex(12)}")
    domain_verified: bool = False
    sso_enabled: bool = False
    allowed_ip_cidrs: list[str] = field(default_factory=list)
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class TenantManagementService:
    """Manages enterprise tenant workspaces, domain verification, and network policies."""

    def __init__(self) -> None:
        self._tenants: dict[str, TenantWorkspace] = {}
        self._by_slug: dict[str, TenantWorkspace] = {}

    def create_tenant(
        self,
        name: str,
        slug: str,
        *,
        plan: TenantPlan = TenantPlan.STARTER,
        primary_domain: str = "",
    ) -> TenantWorkspace:
        """Provision a new isolated tenant workspace."""
        norm_slug = slug.strip().lower()
        if norm_slug in self._by_slug:
            raise ConflictError(f"Tenant slug '{norm_slug}' is already registered")
        tenant = TenantWorkspace(
            name=name.strip(),
            slug=norm_slug,
            plan=plan,
            primary_domain=primary_domain.strip().lower(),
        )
        self._tenants[tenant.id] = tenant
        self._by_slug[norm_slug] = tenant
        return tenant

    def get_tenant(self, tenant_id: str) -> TenantWorkspace:
        if tenant_id not in self._tenants:
            raise NotFoundError(f"TenantWorkspace {tenant_id} not found")
        return self._tenants[tenant_id]

    def verify_domain(self, tenant_id: str, presented_txt_record: str) -> TenantWorkspace:
        """Verify ownership of a tenant's primary domain via DNS TXT token."""
        tenant = self.get_tenant(tenant_id)
        if not tenant.primary_domain:
            raise ValidationError("Tenant has no primary_domain configured")
        if presented_txt_record.strip() != tenant.domain_verification_token:
            raise ValidationError("DNS verification token mismatch")
        tenant.domain_verified = True
        return tenant

    def set_ip_allowlist(self, tenant_id: str, cidrs: list[str]) -> TenantWorkspace:
        """Validate and store CIDR IP allowlist for an enterprise tenant."""
        tenant = self.get_tenant(tenant_id)
        for cidr in cidrs:
            try:
                ipaddress.ip_network(cidr, strict=False)
            except ValueError as exc:
                raise ValidationError(f"Invalid CIDR '{cidr}': {exc}") from exc
        tenant.allowed_ip_cidrs = list(cidrs)
        return tenant

    def is_ip_allowed(self, tenant_id: str, ip_addr: str) -> bool:
        """Return True if IP address is permitted under tenant's allowlist (or no list set)."""
        tenant = self.get_tenant(tenant_id)
        if not tenant.allowed_ip_cidrs:
            return True
        addr = ipaddress.ip_address(ip_addr)
        return any(addr in ipaddress.ip_network(c, strict=False) for c in tenant.allowed_ip_cidrs)

    def suspend_tenant(self, tenant_id: str) -> TenantWorkspace:
        tenant = self.get_tenant(tenant_id)
        tenant.is_active = False
        return tenant
