"""Networking — IPs, rDNS, firewall (incl. import/export), private networks."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class NetworkResource(Resource):
    """Per-service IPs/firewall/private-networks plus account-wide IPs & nets."""

    # -- IPs -------------------------------------------------------------

    def list_ips(self, service_id: str) -> List[JSON]:
        """GET /v1/services/{id}/ips/ -> [IP]"""
        return self._client._request("GET", f"/services/{service_id}/ips/")

    def set_rdns(
        self, ip_id: str, *, rdns: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """PUT /v1/ips/{id}/rdns {rdns} -> {id, rdns}"""
        return self._client._request(
            "PUT",
            f"/ips/{ip_id}/rdns",
            json={"rdns": rdns},
            idempotency_key=idempotency_key,
        )

    # -- firewall --------------------------------------------------------

    def list_firewall_rules(self, service_id: str) -> List[JSON]:
        """GET /v1/services/{id}/firewall/ -> [FirewallRule]"""
        return self._client._request("GET", f"/services/{service_id}/firewall/")

    def create_firewall_rule(
        self,
        service_id: str,
        *,
        direction: str,
        action: str,
        protocol: str,
        port_range: str,
        source_cidr: str,
        priority: int,
        comment: str = "",
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/services/{id}/firewall/ FirewallRule -> 201 FirewallRule"""
        body: JSON = {
            "direction": direction,
            "action": action,
            "protocol": protocol,
            "port_range": port_range,
            "source_cidr": source_cidr,
            "priority": priority,
            "comment": comment,
        }
        return self._client._request(
            "POST",
            f"/services/{service_id}/firewall/",
            json=body,
            idempotency_key=idempotency_key,
        )

    def delete_firewall_rule(
        self,
        service_id: str,
        rule_id: str,
        *,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """DELETE /v1/services/{id}/firewall/{ruleID} -> {status:"deleted"}"""
        return self._client._request(
            "DELETE",
            f"/services/{service_id}/firewall/{rule_id}",
            idempotency_key=idempotency_key,
        )

    def export_firewall(self, service_id: str) -> bytes:
        """GET /v1/services/{id}/firewall/export -> raw JSON attachment bytes"""
        return self._client._request_raw(
            "GET", f"/services/{service_id}/firewall/export"
        )

    def import_firewall(
        self,
        service_id: str,
        ruleset: JSON,
        *,
        idempotency_key: Optional[str] = None,
    ) -> List[JSON]:
        """POST /v1/services/{id}/firewall/import (ruleset doc) -> [FirewallRule]"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/firewall/import",
            json=ruleset,
            idempotency_key=idempotency_key,
        )

    # -- private networks (per service) ---------------------------------

    def list_service_private_networks(self, service_id: str) -> List[JSON]:
        """GET /v1/services/{id}/private-networks/ -> [PrivateNetwork]"""
        return self._client._request(
            "GET", f"/services/{service_id}/private-networks/"
        )

    def attach_private_network(
        self,
        service_id: str,
        *,
        network_id: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/services/{id}/private-networks/ {network_id} -> {status:"attached"}"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/private-networks/",
            json={"network_id": network_id},
            idempotency_key=idempotency_key,
        )

    def detach_private_network(
        self,
        service_id: str,
        network_id: str,
        *,
        idempotency_key: Optional[str] = None,
    ) -> None:
        """DELETE /v1/services/{id}/private-networks/{networkID} -> 204"""
        return self._client._request(
            "DELETE",
            f"/services/{service_id}/private-networks/{network_id}",
            idempotency_key=idempotency_key,
        )

    # -- private networks (account-wide) --------------------------------

    def list_private_networks(self) -> List[JSON]:
        """GET /v1/private-networks/ -> [PrivateNetwork]"""
        return self._client._request("GET", "/private-networks/")

    def create_private_network(
        self,
        *,
        name: str,
        cidr: str,
        location_id: str,
        vlan: Optional[int] = None,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/private-networks/ {name,cidr,location_id,vlan?} -> 201 PrivateNetwork"""
        body: JSON = {"name": name, "cidr": cidr, "location_id": location_id}
        if vlan is not None:
            body["vlan"] = vlan
        return self._client._request(
            "POST", "/private-networks/", json=body, idempotency_key=idempotency_key
        )

    def delete_private_network(
        self, network_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/private-networks/{id} -> 204"""
        return self._client._request(
            "DELETE",
            f"/private-networks/{network_id}",
            idempotency_key=idempotency_key,
        )
