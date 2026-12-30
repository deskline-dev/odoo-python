"""Sync Deskline Odoo client.

Zero runtime dependencies: the client uses ``urllib.request`` from
the standard library.

A transport is any callable with this shape::

    transport(method, url, headers, body_bytes, timeout_seconds)
        -> (status, response_headers, response_body_bytes)

Response header names may use any case. A transport raises an
exception for network-level failures; HTTP error statuses are
returned, not raised.
"""

from __future__ import annotations

import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from email.utils import parsedate_to_datetime
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple

from .errors import APIConnectionError, APIConnectionTimeoutError, DesklineError

__version__ = "0.1.0"

SERVICE_ID = "odoo"
CATEGORY = "accounting"

RESOURCES = [
    {
        "resource": "accounts",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "aged-creditors",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "aged-debtors",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "attachments",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "balance-sheet",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "bank-accounts",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "bank-feed-accounts",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "bank-feed-statements",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "bill-credit-notes",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "bill-payments",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "bills",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "categories",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "companies",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "company-info",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "credit-notes",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "customers",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "departments",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "employees",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "expense-categories",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "expense-reports",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "expenses",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "fiscal-periods",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "general-ledger-transactions",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "goods-receipts",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "invoice-items",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "invoices",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "journal-entries",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "journals",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "ledger-accounts",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "locations",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "payment-methods",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "payments",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "profit-and-loss",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "projects",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "purchase-orders",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "quotes",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "refunds",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "sales-orders",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "sales-receipts",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "subsidiaries",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "suppliers",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "tax-rates",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "time-entries",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "tracking-categories",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "trial-balance",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "vendors",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "items",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "connections",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "organisations",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    },
    {
        "resource": "contacts",
        "operations": [
            "list",
            "get",
            "create",
            "update",
            "void",
            "delete",
            "batch"
        ]
    }
]

_RETRYABLE_STATUSES = (429, 502, 503, 504)
_DEFAULT_BASE_URL = "https://deskline.dev"

Transport = Callable[
    [str, str, Dict[str, str], Optional[bytes], float],
    Tuple[int, Mapping[str, str], bytes],
]


def _urllib_transport(method, url, headers, body, timeout):
    request = urllib.request.Request(url, data=body, method=method)
    for key, value in headers.items():
        request.add_header(key, value)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, dict(response.headers.items()), response.read()
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers.items()) if err.headers else {}, err.read()


def _header(headers: Mapping[str, str], name: str) -> Optional[str]:
    for key, value in headers.items():
        if key.lower() == name.lower():
            return value
    return None


def _parse(status, headers, raw):
    parsed: Any = {}
    if raw:
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            parsed = {}
    if 200 <= status < 300:
        return parsed
    raise DesklineError(status, parsed, _header(headers, "x-request-id"))


class _Base:
    def __init__(self, api_key=None, base_url=None, timeout_seconds=60.0,
                 max_retries=2, retry_base_seconds=0.25, transport=None,
                 sleep=time.sleep):
        self.api_key = api_key if api_key is not None else os.environ.get("DESKLINE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "A Deskline API key is required: pass api_key or set DESKLINE_API_KEY.")
        self.base_url = (base_url or os.environ.get("DESKLINE_BASE_URL")
                         or _DEFAULT_BASE_URL).rstrip("/")
        self.timeout_seconds = float(timeout_seconds)
        self.max_retries = int(max_retries)
        self.retry_base_seconds = float(retry_base_seconds)
        self.transport = transport or _urllib_transport
        self.sleep = sleep

    def _headers(self, extra=None):
        headers = {
            "authorization": "Bearer " + self.api_key,
            "content-type": "application/json",
            "accept": "application/json",
            "user-agent": "deskline-odoo-python/" + __version__,
        }
        if extra:
            headers.update(extra)
        return headers

    def _backoff(self, attempt, headers):
        retry_after = _header(headers, "retry-after") if headers else None
        if retry_after:
            try:
                return min(max(float(retry_after), 0.0), 30.0)
            except ValueError:
                try:
                    when = parsedate_to_datetime(retry_after)
                    return min(max(when.timestamp() - time.time(), 0.0), 30.0)
                except (TypeError, ValueError):
                    pass
        return self.retry_base_seconds * (2 ** attempt) + random.random() * self.retry_base_seconds

    def _dispatch_body(self, resource, operation, consumer_id=None,
                       company_id=None, record=None, record_id=None,
                       limit=None, cursor=None, scopes=None, extra=None):
        body: Dict[str, Any] = {
            "serviceId": SERVICE_ID,
            "category": CATEGORY,
            "resource": resource,
            "operation": operation,
            "scopes": scopes or [
                resource + ":read", resource + ":write", resource + ":delete"],
        }
        if consumer_id:
            body["consumerId"] = consumer_id
        if company_id:
            body["companyId"] = company_id
        if record is not None:
            body["record"] = record
        if record_id is not None:
            body["id"] = record_id
        if limit is not None:
            body["limit"] = limit
        if cursor is not None:
            body["cursor"] = cursor
        if extra:
            body.update(extra)
        return body

    def _dispatch_headers(self, consumer_id=None):
        headers = {"x-deskline-service-id": SERVICE_ID}
        if consumer_id:
            headers["x-deskline-consumer-id"] = consumer_id
        return headers


class DesklineOdooClient(_Base):
    """Deskline client for Odoo. Server-side only: the API key
    is a secret, so never ship it in a browser or a mobile app."""

    def _client_call(self, _kind, body, consumer_id=None):
        return self.dispatch_raw(body, consumer_id=consumer_id)

    def request(self, method, path, body=None, extra_headers=None,
                idempotency_key=None):
        """Generic request helper for any documented operation."""
        headers = self._headers(extra_headers)
        safe = method.upper() == "GET"
        if method.upper() != "GET":
            if isinstance(idempotency_key, str) and idempotency_key:
                headers["idempotency-key"] = idempotency_key
                safe = True
            elif idempotency_key is not False:
                headers["idempotency-key"] = str(uuid.uuid4())
                safe = True
        payload = None if body is None else json.dumps(body).encode("utf-8")
        last_error: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                status, resp_headers, raw = self.transport(
                    method.upper(), self.base_url + path, headers, payload,
                    self.timeout_seconds)
            except Exception as err:  # network-level failure
                last_error = APIConnectionError("Deskline request did not complete.")
                last_error.__cause__ = err
                if not safe or attempt == self.max_retries:
                    raise last_error
                self.sleep(self._backoff(attempt, None))
                continue
            try:
                return _parse(status, resp_headers, raw)
            except DesklineError as err:
                last_error = err
                if not safe or status not in _RETRYABLE_STATUSES or attempt == self.max_retries:
                    raise
                self.sleep(self._backoff(attempt, resp_headers))
        raise last_error if last_error else RuntimeError("Request failed.")

    def health(self):
        """Service health."""
        return self.request("GET", "/health")

    def dispatch(self, resource, operation, consumer_id=None, **fields):
        """One unified dispatch call for Odoo."""
        body = self._dispatch_body(resource, operation, consumer_id=consumer_id,
                                   **fields)
        return self.dispatch_raw(body, consumer_id=consumer_id)

    def dispatch_raw(self, body, consumer_id=None):
        return self.request("POST", "/v1/platform/dispatch", body,
                            extra_headers=self._dispatch_headers(consumer_id))

    def for_consumer(self, consumer_id):
        """Bind the client to one end user so calls stay scoped."""
        return BoundOdooConsumer(self, consumer_id)

    # Hosted connect and webhooks, shared by every Deskline connector.

    def list_end_users(self):
        return self.request("GET", "/v1/end-users")

    def create_end_user(self, input_data):
        return self.request("POST", "/v1/end-users", dict(input_data))

    def get_end_user(self, end_user_id):
        return self.request("GET", "/v1/end-users/" + urllib.parse.quote(str(end_user_id), safe=""))

    def create_auth_session(self, input_data):
        return self.request("POST", "/v1/auth-sessions", dict(input_data))

    def list_webhook_endpoints(self):
        return self.request("GET", "/v1/webhook-endpoints")

    def create_webhook_endpoint(self, input_data):
        return self.request("POST", "/v1/webhook-endpoints", dict(input_data))

    def list_accounts(self, consumer_id=None, limit=None, cursor=None):
        """List one page of accounts records."""
        return self._client_call("dispatch", self._dispatch_body(
            "accounts", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_accounts(self, consumer_id=None, limit=None):
        """Fetch every accounts record, following cursors."""
        return list(self.iterate_accounts(consumer_id=consumer_id, limit=limit))

    def iterate_accounts(self, consumer_id=None, limit=None):
        """Yield every accounts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_accounts(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_accounts(self, record_id, consumer_id=None):
        """Get one accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "accounts", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_accounts(self, record, consumer_id=None):
        """Create a accounts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "accounts", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_accounts(self, record_id, record, consumer_id=None):
        """Update a accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "accounts", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_accounts(self, record_id, consumer_id=None):
        """Void a accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "accounts", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_accounts(self, record_id, consumer_id=None):
        """Delete a accounts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "accounts", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_accounts(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many accounts records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "accounts", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_aged_creditors(self, consumer_id=None, limit=None, cursor=None):
        """List one page of aged-creditors records."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-creditors", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_aged_creditors(self, consumer_id=None, limit=None):
        """Fetch every aged-creditors record, following cursors."""
        return list(self.iterate_aged_creditors(consumer_id=consumer_id, limit=limit))

    def iterate_aged_creditors(self, consumer_id=None, limit=None):
        """Yield every aged-creditors record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_aged_creditors(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_aged_creditors(self, record_id, consumer_id=None):
        """Get one aged-creditors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-creditors", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_aged_creditors(self, record, consumer_id=None):
        """Create a aged-creditors record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-creditors", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_aged_creditors(self, record_id, record, consumer_id=None):
        """Update a aged-creditors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-creditors", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_aged_creditors(self, record_id, consumer_id=None):
        """Void a aged-creditors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-creditors", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_aged_creditors(self, record_id, consumer_id=None):
        """Delete a aged-creditors record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-creditors", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_aged_creditors(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many aged-creditors records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-creditors", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_aged_debtors(self, consumer_id=None, limit=None, cursor=None):
        """List one page of aged-debtors records."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-debtors", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_aged_debtors(self, consumer_id=None, limit=None):
        """Fetch every aged-debtors record, following cursors."""
        return list(self.iterate_aged_debtors(consumer_id=consumer_id, limit=limit))

    def iterate_aged_debtors(self, consumer_id=None, limit=None):
        """Yield every aged-debtors record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_aged_debtors(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_aged_debtors(self, record_id, consumer_id=None):
        """Get one aged-debtors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-debtors", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_aged_debtors(self, record, consumer_id=None):
        """Create a aged-debtors record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-debtors", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_aged_debtors(self, record_id, record, consumer_id=None):
        """Update a aged-debtors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-debtors", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_aged_debtors(self, record_id, consumer_id=None):
        """Void a aged-debtors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-debtors", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_aged_debtors(self, record_id, consumer_id=None):
        """Delete a aged-debtors record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-debtors", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_aged_debtors(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many aged-debtors records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "aged-debtors", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_attachments(self, consumer_id=None, limit=None, cursor=None):
        """List one page of attachments records."""
        return self._client_call("dispatch", self._dispatch_body(
            "attachments", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_attachments(self, consumer_id=None, limit=None):
        """Fetch every attachments record, following cursors."""
        return list(self.iterate_attachments(consumer_id=consumer_id, limit=limit))

    def iterate_attachments(self, consumer_id=None, limit=None):
        """Yield every attachments record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_attachments(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_attachments(self, record_id, consumer_id=None):
        """Get one attachments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "attachments", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_attachments(self, record, consumer_id=None):
        """Create a attachments record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "attachments", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_attachments(self, record_id, record, consumer_id=None):
        """Update a attachments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "attachments", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_attachments(self, record_id, consumer_id=None):
        """Void a attachments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "attachments", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_attachments(self, record_id, consumer_id=None):
        """Delete a attachments record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "attachments", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_attachments(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many attachments records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "attachments", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_balance_sheet(self, consumer_id=None, limit=None, cursor=None):
        """List one page of balance-sheet records."""
        return self._client_call("dispatch", self._dispatch_body(
            "balance-sheet", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_balance_sheet(self, consumer_id=None, limit=None):
        """Fetch every balance-sheet record, following cursors."""
        return list(self.iterate_balance_sheet(consumer_id=consumer_id, limit=limit))

    def iterate_balance_sheet(self, consumer_id=None, limit=None):
        """Yield every balance-sheet record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_balance_sheet(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_balance_sheet(self, record_id, consumer_id=None):
        """Get one balance-sheet record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "balance-sheet", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_balance_sheet(self, record, consumer_id=None):
        """Create a balance-sheet record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "balance-sheet", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_balance_sheet(self, record_id, record, consumer_id=None):
        """Update a balance-sheet record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "balance-sheet", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_balance_sheet(self, record_id, consumer_id=None):
        """Void a balance-sheet record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "balance-sheet", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_balance_sheet(self, record_id, consumer_id=None):
        """Delete a balance-sheet record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "balance-sheet", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_balance_sheet(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many balance-sheet records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "balance-sheet", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_bank_accounts(self, consumer_id=None, limit=None, cursor=None):
        """List one page of bank-accounts records."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-accounts", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_bank_accounts(self, consumer_id=None, limit=None):
        """Fetch every bank-accounts record, following cursors."""
        return list(self.iterate_bank_accounts(consumer_id=consumer_id, limit=limit))

    def iterate_bank_accounts(self, consumer_id=None, limit=None):
        """Yield every bank-accounts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bank_accounts(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bank_accounts(self, record_id, consumer_id=None):
        """Get one bank-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-accounts", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_bank_accounts(self, record, consumer_id=None):
        """Create a bank-accounts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-accounts", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_bank_accounts(self, record_id, record, consumer_id=None):
        """Update a bank-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-accounts", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_bank_accounts(self, record_id, consumer_id=None):
        """Void a bank-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-accounts", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_bank_accounts(self, record_id, consumer_id=None):
        """Delete a bank-accounts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-accounts", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_bank_accounts(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many bank-accounts records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-accounts", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_bank_feed_accounts(self, consumer_id=None, limit=None, cursor=None):
        """List one page of bank-feed-accounts records."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-accounts", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_bank_feed_accounts(self, consumer_id=None, limit=None):
        """Fetch every bank-feed-accounts record, following cursors."""
        return list(self.iterate_bank_feed_accounts(consumer_id=consumer_id, limit=limit))

    def iterate_bank_feed_accounts(self, consumer_id=None, limit=None):
        """Yield every bank-feed-accounts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bank_feed_accounts(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bank_feed_accounts(self, record_id, consumer_id=None):
        """Get one bank-feed-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-accounts", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_bank_feed_accounts(self, record, consumer_id=None):
        """Create a bank-feed-accounts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-accounts", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_bank_feed_accounts(self, record_id, record, consumer_id=None):
        """Update a bank-feed-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-accounts", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_bank_feed_accounts(self, record_id, consumer_id=None):
        """Void a bank-feed-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-accounts", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_bank_feed_accounts(self, record_id, consumer_id=None):
        """Delete a bank-feed-accounts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-accounts", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_bank_feed_accounts(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many bank-feed-accounts records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-accounts", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_bank_feed_statements(self, consumer_id=None, limit=None, cursor=None):
        """List one page of bank-feed-statements records."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-statements", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_bank_feed_statements(self, consumer_id=None, limit=None):
        """Fetch every bank-feed-statements record, following cursors."""
        return list(self.iterate_bank_feed_statements(consumer_id=consumer_id, limit=limit))

    def iterate_bank_feed_statements(self, consumer_id=None, limit=None):
        """Yield every bank-feed-statements record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bank_feed_statements(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bank_feed_statements(self, record_id, consumer_id=None):
        """Get one bank-feed-statements record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-statements", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_bank_feed_statements(self, record, consumer_id=None):
        """Create a bank-feed-statements record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-statements", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_bank_feed_statements(self, record_id, record, consumer_id=None):
        """Update a bank-feed-statements record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-statements", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_bank_feed_statements(self, record_id, consumer_id=None):
        """Void a bank-feed-statements record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-statements", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_bank_feed_statements(self, record_id, consumer_id=None):
        """Delete a bank-feed-statements record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-statements", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_bank_feed_statements(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many bank-feed-statements records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "bank-feed-statements", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_bill_credit_notes(self, consumer_id=None, limit=None, cursor=None):
        """List one page of bill-credit-notes records."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-credit-notes", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_bill_credit_notes(self, consumer_id=None, limit=None):
        """Fetch every bill-credit-notes record, following cursors."""
        return list(self.iterate_bill_credit_notes(consumer_id=consumer_id, limit=limit))

    def iterate_bill_credit_notes(self, consumer_id=None, limit=None):
        """Yield every bill-credit-notes record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bill_credit_notes(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bill_credit_notes(self, record_id, consumer_id=None):
        """Get one bill-credit-notes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-credit-notes", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_bill_credit_notes(self, record, consumer_id=None):
        """Create a bill-credit-notes record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-credit-notes", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_bill_credit_notes(self, record_id, record, consumer_id=None):
        """Update a bill-credit-notes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-credit-notes", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_bill_credit_notes(self, record_id, consumer_id=None):
        """Void a bill-credit-notes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-credit-notes", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_bill_credit_notes(self, record_id, consumer_id=None):
        """Delete a bill-credit-notes record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-credit-notes", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_bill_credit_notes(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many bill-credit-notes records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-credit-notes", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_bill_payments(self, consumer_id=None, limit=None, cursor=None):
        """List one page of bill-payments records."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-payments", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_bill_payments(self, consumer_id=None, limit=None):
        """Fetch every bill-payments record, following cursors."""
        return list(self.iterate_bill_payments(consumer_id=consumer_id, limit=limit))

    def iterate_bill_payments(self, consumer_id=None, limit=None):
        """Yield every bill-payments record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bill_payments(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bill_payments(self, record_id, consumer_id=None):
        """Get one bill-payments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-payments", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_bill_payments(self, record, consumer_id=None):
        """Create a bill-payments record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-payments", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_bill_payments(self, record_id, record, consumer_id=None):
        """Update a bill-payments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-payments", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_bill_payments(self, record_id, consumer_id=None):
        """Void a bill-payments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-payments", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_bill_payments(self, record_id, consumer_id=None):
        """Delete a bill-payments record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-payments", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_bill_payments(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many bill-payments records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "bill-payments", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_bills(self, consumer_id=None, limit=None, cursor=None):
        """List one page of bills records."""
        return self._client_call("dispatch", self._dispatch_body(
            "bills", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_bills(self, consumer_id=None, limit=None):
        """Fetch every bills record, following cursors."""
        return list(self.iterate_bills(consumer_id=consumer_id, limit=limit))

    def iterate_bills(self, consumer_id=None, limit=None):
        """Yield every bills record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bills(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bills(self, record_id, consumer_id=None):
        """Get one bills record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bills", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_bills(self, record, consumer_id=None):
        """Create a bills record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bills", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_bills(self, record_id, record, consumer_id=None):
        """Update a bills record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bills", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_bills(self, record_id, consumer_id=None):
        """Void a bills record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "bills", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_bills(self, record_id, consumer_id=None):
        """Delete a bills record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "bills", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_bills(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many bills records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "bills", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_categories(self, consumer_id=None, limit=None, cursor=None):
        """List one page of categories records."""
        return self._client_call("dispatch", self._dispatch_body(
            "categories", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_categories(self, consumer_id=None, limit=None):
        """Fetch every categories record, following cursors."""
        return list(self.iterate_categories(consumer_id=consumer_id, limit=limit))

    def iterate_categories(self, consumer_id=None, limit=None):
        """Yield every categories record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_categories(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_categories(self, record_id, consumer_id=None):
        """Get one categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "categories", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_categories(self, record, consumer_id=None):
        """Create a categories record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "categories", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_categories(self, record_id, record, consumer_id=None):
        """Update a categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "categories", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_categories(self, record_id, consumer_id=None):
        """Void a categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "categories", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_categories(self, record_id, consumer_id=None):
        """Delete a categories record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "categories", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_categories(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many categories records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "categories", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_companies(self, consumer_id=None, limit=None, cursor=None):
        """List one page of companies records."""
        return self._client_call("dispatch", self._dispatch_body(
            "companies", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_companies(self, consumer_id=None, limit=None):
        """Fetch every companies record, following cursors."""
        return list(self.iterate_companies(consumer_id=consumer_id, limit=limit))

    def iterate_companies(self, consumer_id=None, limit=None):
        """Yield every companies record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_companies(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_companies(self, record_id, consumer_id=None):
        """Get one companies record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "companies", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_companies(self, record, consumer_id=None):
        """Create a companies record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "companies", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_companies(self, record_id, record, consumer_id=None):
        """Update a companies record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "companies", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_companies(self, record_id, consumer_id=None):
        """Void a companies record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "companies", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_companies(self, record_id, consumer_id=None):
        """Delete a companies record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "companies", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_companies(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many companies records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "companies", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_company_info(self, consumer_id=None, limit=None, cursor=None):
        """List one page of company-info records."""
        return self._client_call("dispatch", self._dispatch_body(
            "company-info", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_company_info(self, consumer_id=None, limit=None):
        """Fetch every company-info record, following cursors."""
        return list(self.iterate_company_info(consumer_id=consumer_id, limit=limit))

    def iterate_company_info(self, consumer_id=None, limit=None):
        """Yield every company-info record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_company_info(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_company_info(self, record_id, consumer_id=None):
        """Get one company-info record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "company-info", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_company_info(self, record, consumer_id=None):
        """Create a company-info record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "company-info", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_company_info(self, record_id, record, consumer_id=None):
        """Update a company-info record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "company-info", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_company_info(self, record_id, consumer_id=None):
        """Void a company-info record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "company-info", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_company_info(self, record_id, consumer_id=None):
        """Delete a company-info record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "company-info", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_company_info(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many company-info records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "company-info", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_credit_notes(self, consumer_id=None, limit=None, cursor=None):
        """List one page of credit-notes records."""
        return self._client_call("dispatch", self._dispatch_body(
            "credit-notes", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_credit_notes(self, consumer_id=None, limit=None):
        """Fetch every credit-notes record, following cursors."""
        return list(self.iterate_credit_notes(consumer_id=consumer_id, limit=limit))

    def iterate_credit_notes(self, consumer_id=None, limit=None):
        """Yield every credit-notes record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_credit_notes(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_credit_notes(self, record_id, consumer_id=None):
        """Get one credit-notes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "credit-notes", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_credit_notes(self, record, consumer_id=None):
        """Create a credit-notes record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "credit-notes", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_credit_notes(self, record_id, record, consumer_id=None):
        """Update a credit-notes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "credit-notes", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_credit_notes(self, record_id, consumer_id=None):
        """Void a credit-notes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "credit-notes", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_credit_notes(self, record_id, consumer_id=None):
        """Delete a credit-notes record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "credit-notes", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_credit_notes(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many credit-notes records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "credit-notes", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_customers(self, consumer_id=None, limit=None, cursor=None):
        """List one page of customers records."""
        return self._client_call("dispatch", self._dispatch_body(
            "customers", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_customers(self, consumer_id=None, limit=None):
        """Fetch every customers record, following cursors."""
        return list(self.iterate_customers(consumer_id=consumer_id, limit=limit))

    def iterate_customers(self, consumer_id=None, limit=None):
        """Yield every customers record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_customers(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_customers(self, record_id, consumer_id=None):
        """Get one customers record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "customers", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_customers(self, record, consumer_id=None):
        """Create a customers record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "customers", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_customers(self, record_id, record, consumer_id=None):
        """Update a customers record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "customers", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_customers(self, record_id, consumer_id=None):
        """Void a customers record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "customers", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_customers(self, record_id, consumer_id=None):
        """Delete a customers record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "customers", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_customers(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many customers records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "customers", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_departments(self, consumer_id=None, limit=None, cursor=None):
        """List one page of departments records."""
        return self._client_call("dispatch", self._dispatch_body(
            "departments", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_departments(self, consumer_id=None, limit=None):
        """Fetch every departments record, following cursors."""
        return list(self.iterate_departments(consumer_id=consumer_id, limit=limit))

    def iterate_departments(self, consumer_id=None, limit=None):
        """Yield every departments record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_departments(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_departments(self, record_id, consumer_id=None):
        """Get one departments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "departments", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_departments(self, record, consumer_id=None):
        """Create a departments record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "departments", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_departments(self, record_id, record, consumer_id=None):
        """Update a departments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "departments", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_departments(self, record_id, consumer_id=None):
        """Void a departments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "departments", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_departments(self, record_id, consumer_id=None):
        """Delete a departments record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "departments", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_departments(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many departments records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "departments", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_employees(self, consumer_id=None, limit=None, cursor=None):
        """List one page of employees records."""
        return self._client_call("dispatch", self._dispatch_body(
            "employees", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_employees(self, consumer_id=None, limit=None):
        """Fetch every employees record, following cursors."""
        return list(self.iterate_employees(consumer_id=consumer_id, limit=limit))

    def iterate_employees(self, consumer_id=None, limit=None):
        """Yield every employees record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_employees(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_employees(self, record_id, consumer_id=None):
        """Get one employees record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "employees", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_employees(self, record, consumer_id=None):
        """Create a employees record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "employees", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_employees(self, record_id, record, consumer_id=None):
        """Update a employees record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "employees", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_employees(self, record_id, consumer_id=None):
        """Void a employees record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "employees", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_employees(self, record_id, consumer_id=None):
        """Delete a employees record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "employees", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_employees(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many employees records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "employees", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_expense_categories(self, consumer_id=None, limit=None, cursor=None):
        """List one page of expense-categories records."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-categories", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_expense_categories(self, consumer_id=None, limit=None):
        """Fetch every expense-categories record, following cursors."""
        return list(self.iterate_expense_categories(consumer_id=consumer_id, limit=limit))

    def iterate_expense_categories(self, consumer_id=None, limit=None):
        """Yield every expense-categories record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_expense_categories(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_expense_categories(self, record_id, consumer_id=None):
        """Get one expense-categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-categories", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_expense_categories(self, record, consumer_id=None):
        """Create a expense-categories record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-categories", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_expense_categories(self, record_id, record, consumer_id=None):
        """Update a expense-categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-categories", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_expense_categories(self, record_id, consumer_id=None):
        """Void a expense-categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-categories", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_expense_categories(self, record_id, consumer_id=None):
        """Delete a expense-categories record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-categories", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_expense_categories(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many expense-categories records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-categories", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_expense_reports(self, consumer_id=None, limit=None, cursor=None):
        """List one page of expense-reports records."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-reports", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_expense_reports(self, consumer_id=None, limit=None):
        """Fetch every expense-reports record, following cursors."""
        return list(self.iterate_expense_reports(consumer_id=consumer_id, limit=limit))

    def iterate_expense_reports(self, consumer_id=None, limit=None):
        """Yield every expense-reports record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_expense_reports(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_expense_reports(self, record_id, consumer_id=None):
        """Get one expense-reports record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-reports", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_expense_reports(self, record, consumer_id=None):
        """Create a expense-reports record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-reports", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_expense_reports(self, record_id, record, consumer_id=None):
        """Update a expense-reports record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-reports", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_expense_reports(self, record_id, consumer_id=None):
        """Void a expense-reports record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-reports", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_expense_reports(self, record_id, consumer_id=None):
        """Delete a expense-reports record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-reports", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_expense_reports(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many expense-reports records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "expense-reports", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_expenses(self, consumer_id=None, limit=None, cursor=None):
        """List one page of expenses records."""
        return self._client_call("dispatch", self._dispatch_body(
            "expenses", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_expenses(self, consumer_id=None, limit=None):
        """Fetch every expenses record, following cursors."""
        return list(self.iterate_expenses(consumer_id=consumer_id, limit=limit))

    def iterate_expenses(self, consumer_id=None, limit=None):
        """Yield every expenses record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_expenses(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_expenses(self, record_id, consumer_id=None):
        """Get one expenses record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expenses", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_expenses(self, record, consumer_id=None):
        """Create a expenses record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "expenses", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_expenses(self, record_id, record, consumer_id=None):
        """Update a expenses record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expenses", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_expenses(self, record_id, consumer_id=None):
        """Void a expenses record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "expenses", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_expenses(self, record_id, consumer_id=None):
        """Delete a expenses record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "expenses", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_expenses(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many expenses records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "expenses", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_fiscal_periods(self, consumer_id=None, limit=None, cursor=None):
        """List one page of fiscal-periods records."""
        return self._client_call("dispatch", self._dispatch_body(
            "fiscal-periods", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_fiscal_periods(self, consumer_id=None, limit=None):
        """Fetch every fiscal-periods record, following cursors."""
        return list(self.iterate_fiscal_periods(consumer_id=consumer_id, limit=limit))

    def iterate_fiscal_periods(self, consumer_id=None, limit=None):
        """Yield every fiscal-periods record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_fiscal_periods(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_fiscal_periods(self, record_id, consumer_id=None):
        """Get one fiscal-periods record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "fiscal-periods", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_fiscal_periods(self, record, consumer_id=None):
        """Create a fiscal-periods record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "fiscal-periods", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_fiscal_periods(self, record_id, record, consumer_id=None):
        """Update a fiscal-periods record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "fiscal-periods", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_fiscal_periods(self, record_id, consumer_id=None):
        """Void a fiscal-periods record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "fiscal-periods", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_fiscal_periods(self, record_id, consumer_id=None):
        """Delete a fiscal-periods record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "fiscal-periods", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_fiscal_periods(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many fiscal-periods records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "fiscal-periods", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_general_ledger_transactions(self, consumer_id=None, limit=None, cursor=None):
        """List one page of general-ledger-transactions records."""
        return self._client_call("dispatch", self._dispatch_body(
            "general-ledger-transactions", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_general_ledger_transactions(self, consumer_id=None, limit=None):
        """Fetch every general-ledger-transactions record, following cursors."""
        return list(self.iterate_general_ledger_transactions(consumer_id=consumer_id, limit=limit))

    def iterate_general_ledger_transactions(self, consumer_id=None, limit=None):
        """Yield every general-ledger-transactions record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_general_ledger_transactions(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_general_ledger_transactions(self, record_id, consumer_id=None):
        """Get one general-ledger-transactions record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "general-ledger-transactions", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_general_ledger_transactions(self, record, consumer_id=None):
        """Create a general-ledger-transactions record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "general-ledger-transactions", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_general_ledger_transactions(self, record_id, record, consumer_id=None):
        """Update a general-ledger-transactions record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "general-ledger-transactions", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_general_ledger_transactions(self, record_id, consumer_id=None):
        """Void a general-ledger-transactions record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "general-ledger-transactions", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_general_ledger_transactions(self, record_id, consumer_id=None):
        """Delete a general-ledger-transactions record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "general-ledger-transactions", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_general_ledger_transactions(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many general-ledger-transactions records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "general-ledger-transactions", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_goods_receipts(self, consumer_id=None, limit=None, cursor=None):
        """List one page of goods-receipts records."""
        return self._client_call("dispatch", self._dispatch_body(
            "goods-receipts", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_goods_receipts(self, consumer_id=None, limit=None):
        """Fetch every goods-receipts record, following cursors."""
        return list(self.iterate_goods_receipts(consumer_id=consumer_id, limit=limit))

    def iterate_goods_receipts(self, consumer_id=None, limit=None):
        """Yield every goods-receipts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_goods_receipts(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_goods_receipts(self, record_id, consumer_id=None):
        """Get one goods-receipts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "goods-receipts", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_goods_receipts(self, record, consumer_id=None):
        """Create a goods-receipts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "goods-receipts", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_goods_receipts(self, record_id, record, consumer_id=None):
        """Update a goods-receipts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "goods-receipts", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_goods_receipts(self, record_id, consumer_id=None):
        """Void a goods-receipts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "goods-receipts", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_goods_receipts(self, record_id, consumer_id=None):
        """Delete a goods-receipts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "goods-receipts", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_goods_receipts(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many goods-receipts records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "goods-receipts", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_invoice_items(self, consumer_id=None, limit=None, cursor=None):
        """List one page of invoice-items records."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoice-items", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_invoice_items(self, consumer_id=None, limit=None):
        """Fetch every invoice-items record, following cursors."""
        return list(self.iterate_invoice_items(consumer_id=consumer_id, limit=limit))

    def iterate_invoice_items(self, consumer_id=None, limit=None):
        """Yield every invoice-items record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_invoice_items(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_invoice_items(self, record_id, consumer_id=None):
        """Get one invoice-items record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoice-items", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_invoice_items(self, record, consumer_id=None):
        """Create a invoice-items record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoice-items", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_invoice_items(self, record_id, record, consumer_id=None):
        """Update a invoice-items record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoice-items", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_invoice_items(self, record_id, consumer_id=None):
        """Void a invoice-items record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoice-items", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_invoice_items(self, record_id, consumer_id=None):
        """Delete a invoice-items record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoice-items", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_invoice_items(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many invoice-items records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoice-items", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_invoices(self, consumer_id=None, limit=None, cursor=None):
        """List one page of invoices records."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoices", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_invoices(self, consumer_id=None, limit=None):
        """Fetch every invoices record, following cursors."""
        return list(self.iterate_invoices(consumer_id=consumer_id, limit=limit))

    def iterate_invoices(self, consumer_id=None, limit=None):
        """Yield every invoices record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_invoices(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_invoices(self, record_id, consumer_id=None):
        """Get one invoices record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoices", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_invoices(self, record, consumer_id=None):
        """Create a invoices record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoices", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_invoices(self, record_id, record, consumer_id=None):
        """Update a invoices record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoices", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_invoices(self, record_id, consumer_id=None):
        """Void a invoices record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoices", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_invoices(self, record_id, consumer_id=None):
        """Delete a invoices record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoices", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_invoices(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many invoices records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "invoices", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_journal_entries(self, consumer_id=None, limit=None, cursor=None):
        """List one page of journal-entries records."""
        return self._client_call("dispatch", self._dispatch_body(
            "journal-entries", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_journal_entries(self, consumer_id=None, limit=None):
        """Fetch every journal-entries record, following cursors."""
        return list(self.iterate_journal_entries(consumer_id=consumer_id, limit=limit))

    def iterate_journal_entries(self, consumer_id=None, limit=None):
        """Yield every journal-entries record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_journal_entries(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_journal_entries(self, record_id, consumer_id=None):
        """Get one journal-entries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "journal-entries", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_journal_entries(self, record, consumer_id=None):
        """Create a journal-entries record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "journal-entries", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_journal_entries(self, record_id, record, consumer_id=None):
        """Update a journal-entries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "journal-entries", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_journal_entries(self, record_id, consumer_id=None):
        """Void a journal-entries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "journal-entries", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_journal_entries(self, record_id, consumer_id=None):
        """Delete a journal-entries record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "journal-entries", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_journal_entries(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many journal-entries records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "journal-entries", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_journals(self, consumer_id=None, limit=None, cursor=None):
        """List one page of journals records."""
        return self._client_call("dispatch", self._dispatch_body(
            "journals", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_journals(self, consumer_id=None, limit=None):
        """Fetch every journals record, following cursors."""
        return list(self.iterate_journals(consumer_id=consumer_id, limit=limit))

    def iterate_journals(self, consumer_id=None, limit=None):
        """Yield every journals record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_journals(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_journals(self, record_id, consumer_id=None):
        """Get one journals record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "journals", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_journals(self, record, consumer_id=None):
        """Create a journals record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "journals", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_journals(self, record_id, record, consumer_id=None):
        """Update a journals record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "journals", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_journals(self, record_id, consumer_id=None):
        """Void a journals record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "journals", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_journals(self, record_id, consumer_id=None):
        """Delete a journals record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "journals", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_journals(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many journals records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "journals", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_ledger_accounts(self, consumer_id=None, limit=None, cursor=None):
        """List one page of ledger-accounts records."""
        return self._client_call("dispatch", self._dispatch_body(
            "ledger-accounts", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_ledger_accounts(self, consumer_id=None, limit=None):
        """Fetch every ledger-accounts record, following cursors."""
        return list(self.iterate_ledger_accounts(consumer_id=consumer_id, limit=limit))

    def iterate_ledger_accounts(self, consumer_id=None, limit=None):
        """Yield every ledger-accounts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_ledger_accounts(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_ledger_accounts(self, record_id, consumer_id=None):
        """Get one ledger-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "ledger-accounts", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_ledger_accounts(self, record, consumer_id=None):
        """Create a ledger-accounts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "ledger-accounts", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_ledger_accounts(self, record_id, record, consumer_id=None):
        """Update a ledger-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "ledger-accounts", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_ledger_accounts(self, record_id, consumer_id=None):
        """Void a ledger-accounts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "ledger-accounts", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_ledger_accounts(self, record_id, consumer_id=None):
        """Delete a ledger-accounts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "ledger-accounts", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_ledger_accounts(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many ledger-accounts records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "ledger-accounts", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_locations(self, consumer_id=None, limit=None, cursor=None):
        """List one page of locations records."""
        return self._client_call("dispatch", self._dispatch_body(
            "locations", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_locations(self, consumer_id=None, limit=None):
        """Fetch every locations record, following cursors."""
        return list(self.iterate_locations(consumer_id=consumer_id, limit=limit))

    def iterate_locations(self, consumer_id=None, limit=None):
        """Yield every locations record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_locations(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_locations(self, record_id, consumer_id=None):
        """Get one locations record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "locations", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_locations(self, record, consumer_id=None):
        """Create a locations record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "locations", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_locations(self, record_id, record, consumer_id=None):
        """Update a locations record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "locations", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_locations(self, record_id, consumer_id=None):
        """Void a locations record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "locations", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_locations(self, record_id, consumer_id=None):
        """Delete a locations record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "locations", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_locations(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many locations records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "locations", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_payment_methods(self, consumer_id=None, limit=None, cursor=None):
        """List one page of payment-methods records."""
        return self._client_call("dispatch", self._dispatch_body(
            "payment-methods", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_payment_methods(self, consumer_id=None, limit=None):
        """Fetch every payment-methods record, following cursors."""
        return list(self.iterate_payment_methods(consumer_id=consumer_id, limit=limit))

    def iterate_payment_methods(self, consumer_id=None, limit=None):
        """Yield every payment-methods record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_payment_methods(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_payment_methods(self, record_id, consumer_id=None):
        """Get one payment-methods record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "payment-methods", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_payment_methods(self, record, consumer_id=None):
        """Create a payment-methods record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "payment-methods", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_payment_methods(self, record_id, record, consumer_id=None):
        """Update a payment-methods record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "payment-methods", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_payment_methods(self, record_id, consumer_id=None):
        """Void a payment-methods record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "payment-methods", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_payment_methods(self, record_id, consumer_id=None):
        """Delete a payment-methods record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "payment-methods", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_payment_methods(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many payment-methods records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "payment-methods", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_payments(self, consumer_id=None, limit=None, cursor=None):
        """List one page of payments records."""
        return self._client_call("dispatch", self._dispatch_body(
            "payments", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_payments(self, consumer_id=None, limit=None):
        """Fetch every payments record, following cursors."""
        return list(self.iterate_payments(consumer_id=consumer_id, limit=limit))

    def iterate_payments(self, consumer_id=None, limit=None):
        """Yield every payments record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_payments(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_payments(self, record_id, consumer_id=None):
        """Get one payments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "payments", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_payments(self, record, consumer_id=None):
        """Create a payments record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "payments", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_payments(self, record_id, record, consumer_id=None):
        """Update a payments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "payments", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_payments(self, record_id, consumer_id=None):
        """Void a payments record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "payments", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_payments(self, record_id, consumer_id=None):
        """Delete a payments record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "payments", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_payments(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many payments records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "payments", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_profit_and_loss(self, consumer_id=None, limit=None, cursor=None):
        """List one page of profit-and-loss records."""
        return self._client_call("dispatch", self._dispatch_body(
            "profit-and-loss", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_profit_and_loss(self, consumer_id=None, limit=None):
        """Fetch every profit-and-loss record, following cursors."""
        return list(self.iterate_profit_and_loss(consumer_id=consumer_id, limit=limit))

    def iterate_profit_and_loss(self, consumer_id=None, limit=None):
        """Yield every profit-and-loss record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_profit_and_loss(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_profit_and_loss(self, record_id, consumer_id=None):
        """Get one profit-and-loss record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "profit-and-loss", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_profit_and_loss(self, record, consumer_id=None):
        """Create a profit-and-loss record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "profit-and-loss", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_profit_and_loss(self, record_id, record, consumer_id=None):
        """Update a profit-and-loss record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "profit-and-loss", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_profit_and_loss(self, record_id, consumer_id=None):
        """Void a profit-and-loss record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "profit-and-loss", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_profit_and_loss(self, record_id, consumer_id=None):
        """Delete a profit-and-loss record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "profit-and-loss", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_profit_and_loss(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many profit-and-loss records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "profit-and-loss", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_projects(self, consumer_id=None, limit=None, cursor=None):
        """List one page of projects records."""
        return self._client_call("dispatch", self._dispatch_body(
            "projects", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_projects(self, consumer_id=None, limit=None):
        """Fetch every projects record, following cursors."""
        return list(self.iterate_projects(consumer_id=consumer_id, limit=limit))

    def iterate_projects(self, consumer_id=None, limit=None):
        """Yield every projects record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_projects(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_projects(self, record_id, consumer_id=None):
        """Get one projects record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "projects", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_projects(self, record, consumer_id=None):
        """Create a projects record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "projects", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_projects(self, record_id, record, consumer_id=None):
        """Update a projects record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "projects", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_projects(self, record_id, consumer_id=None):
        """Void a projects record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "projects", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_projects(self, record_id, consumer_id=None):
        """Delete a projects record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "projects", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_projects(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many projects records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "projects", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_purchase_orders(self, consumer_id=None, limit=None, cursor=None):
        """List one page of purchase-orders records."""
        return self._client_call("dispatch", self._dispatch_body(
            "purchase-orders", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_purchase_orders(self, consumer_id=None, limit=None):
        """Fetch every purchase-orders record, following cursors."""
        return list(self.iterate_purchase_orders(consumer_id=consumer_id, limit=limit))

    def iterate_purchase_orders(self, consumer_id=None, limit=None):
        """Yield every purchase-orders record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_purchase_orders(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_purchase_orders(self, record_id, consumer_id=None):
        """Get one purchase-orders record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "purchase-orders", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_purchase_orders(self, record, consumer_id=None):
        """Create a purchase-orders record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "purchase-orders", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_purchase_orders(self, record_id, record, consumer_id=None):
        """Update a purchase-orders record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "purchase-orders", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_purchase_orders(self, record_id, consumer_id=None):
        """Void a purchase-orders record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "purchase-orders", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_purchase_orders(self, record_id, consumer_id=None):
        """Delete a purchase-orders record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "purchase-orders", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_purchase_orders(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many purchase-orders records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "purchase-orders", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_quotes(self, consumer_id=None, limit=None, cursor=None):
        """List one page of quotes records."""
        return self._client_call("dispatch", self._dispatch_body(
            "quotes", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_quotes(self, consumer_id=None, limit=None):
        """Fetch every quotes record, following cursors."""
        return list(self.iterate_quotes(consumer_id=consumer_id, limit=limit))

    def iterate_quotes(self, consumer_id=None, limit=None):
        """Yield every quotes record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_quotes(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_quotes(self, record_id, consumer_id=None):
        """Get one quotes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "quotes", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_quotes(self, record, consumer_id=None):
        """Create a quotes record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "quotes", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_quotes(self, record_id, record, consumer_id=None):
        """Update a quotes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "quotes", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_quotes(self, record_id, consumer_id=None):
        """Void a quotes record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "quotes", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_quotes(self, record_id, consumer_id=None):
        """Delete a quotes record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "quotes", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_quotes(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many quotes records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "quotes", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_refunds(self, consumer_id=None, limit=None, cursor=None):
        """List one page of refunds records."""
        return self._client_call("dispatch", self._dispatch_body(
            "refunds", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_refunds(self, consumer_id=None, limit=None):
        """Fetch every refunds record, following cursors."""
        return list(self.iterate_refunds(consumer_id=consumer_id, limit=limit))

    def iterate_refunds(self, consumer_id=None, limit=None):
        """Yield every refunds record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_refunds(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_refunds(self, record_id, consumer_id=None):
        """Get one refunds record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "refunds", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_refunds(self, record, consumer_id=None):
        """Create a refunds record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "refunds", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_refunds(self, record_id, record, consumer_id=None):
        """Update a refunds record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "refunds", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_refunds(self, record_id, consumer_id=None):
        """Void a refunds record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "refunds", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_refunds(self, record_id, consumer_id=None):
        """Delete a refunds record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "refunds", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_refunds(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many refunds records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "refunds", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_sales_orders(self, consumer_id=None, limit=None, cursor=None):
        """List one page of sales-orders records."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-orders", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_sales_orders(self, consumer_id=None, limit=None):
        """Fetch every sales-orders record, following cursors."""
        return list(self.iterate_sales_orders(consumer_id=consumer_id, limit=limit))

    def iterate_sales_orders(self, consumer_id=None, limit=None):
        """Yield every sales-orders record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_sales_orders(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_sales_orders(self, record_id, consumer_id=None):
        """Get one sales-orders record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-orders", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_sales_orders(self, record, consumer_id=None):
        """Create a sales-orders record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-orders", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_sales_orders(self, record_id, record, consumer_id=None):
        """Update a sales-orders record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-orders", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_sales_orders(self, record_id, consumer_id=None):
        """Void a sales-orders record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-orders", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_sales_orders(self, record_id, consumer_id=None):
        """Delete a sales-orders record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-orders", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_sales_orders(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many sales-orders records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-orders", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_sales_receipts(self, consumer_id=None, limit=None, cursor=None):
        """List one page of sales-receipts records."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-receipts", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_sales_receipts(self, consumer_id=None, limit=None):
        """Fetch every sales-receipts record, following cursors."""
        return list(self.iterate_sales_receipts(consumer_id=consumer_id, limit=limit))

    def iterate_sales_receipts(self, consumer_id=None, limit=None):
        """Yield every sales-receipts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_sales_receipts(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_sales_receipts(self, record_id, consumer_id=None):
        """Get one sales-receipts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-receipts", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_sales_receipts(self, record, consumer_id=None):
        """Create a sales-receipts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-receipts", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_sales_receipts(self, record_id, record, consumer_id=None):
        """Update a sales-receipts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-receipts", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_sales_receipts(self, record_id, consumer_id=None):
        """Void a sales-receipts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-receipts", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_sales_receipts(self, record_id, consumer_id=None):
        """Delete a sales-receipts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-receipts", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_sales_receipts(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many sales-receipts records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "sales-receipts", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_subsidiaries(self, consumer_id=None, limit=None, cursor=None):
        """List one page of subsidiaries records."""
        return self._client_call("dispatch", self._dispatch_body(
            "subsidiaries", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_subsidiaries(self, consumer_id=None, limit=None):
        """Fetch every subsidiaries record, following cursors."""
        return list(self.iterate_subsidiaries(consumer_id=consumer_id, limit=limit))

    def iterate_subsidiaries(self, consumer_id=None, limit=None):
        """Yield every subsidiaries record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_subsidiaries(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_subsidiaries(self, record_id, consumer_id=None):
        """Get one subsidiaries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "subsidiaries", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_subsidiaries(self, record, consumer_id=None):
        """Create a subsidiaries record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "subsidiaries", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_subsidiaries(self, record_id, record, consumer_id=None):
        """Update a subsidiaries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "subsidiaries", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_subsidiaries(self, record_id, consumer_id=None):
        """Void a subsidiaries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "subsidiaries", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_subsidiaries(self, record_id, consumer_id=None):
        """Delete a subsidiaries record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "subsidiaries", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_subsidiaries(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many subsidiaries records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "subsidiaries", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_suppliers(self, consumer_id=None, limit=None, cursor=None):
        """List one page of suppliers records."""
        return self._client_call("dispatch", self._dispatch_body(
            "suppliers", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_suppliers(self, consumer_id=None, limit=None):
        """Fetch every suppliers record, following cursors."""
        return list(self.iterate_suppliers(consumer_id=consumer_id, limit=limit))

    def iterate_suppliers(self, consumer_id=None, limit=None):
        """Yield every suppliers record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_suppliers(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_suppliers(self, record_id, consumer_id=None):
        """Get one suppliers record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "suppliers", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_suppliers(self, record, consumer_id=None):
        """Create a suppliers record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "suppliers", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_suppliers(self, record_id, record, consumer_id=None):
        """Update a suppliers record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "suppliers", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_suppliers(self, record_id, consumer_id=None):
        """Void a suppliers record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "suppliers", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_suppliers(self, record_id, consumer_id=None):
        """Delete a suppliers record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "suppliers", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_suppliers(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many suppliers records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "suppliers", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_tax_rates(self, consumer_id=None, limit=None, cursor=None):
        """List one page of tax-rates records."""
        return self._client_call("dispatch", self._dispatch_body(
            "tax-rates", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_tax_rates(self, consumer_id=None, limit=None):
        """Fetch every tax-rates record, following cursors."""
        return list(self.iterate_tax_rates(consumer_id=consumer_id, limit=limit))

    def iterate_tax_rates(self, consumer_id=None, limit=None):
        """Yield every tax-rates record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_tax_rates(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_tax_rates(self, record_id, consumer_id=None):
        """Get one tax-rates record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "tax-rates", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_tax_rates(self, record, consumer_id=None):
        """Create a tax-rates record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "tax-rates", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_tax_rates(self, record_id, record, consumer_id=None):
        """Update a tax-rates record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "tax-rates", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_tax_rates(self, record_id, consumer_id=None):
        """Void a tax-rates record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "tax-rates", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_tax_rates(self, record_id, consumer_id=None):
        """Delete a tax-rates record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "tax-rates", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_tax_rates(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many tax-rates records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "tax-rates", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_time_entries(self, consumer_id=None, limit=None, cursor=None):
        """List one page of time-entries records."""
        return self._client_call("dispatch", self._dispatch_body(
            "time-entries", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_time_entries(self, consumer_id=None, limit=None):
        """Fetch every time-entries record, following cursors."""
        return list(self.iterate_time_entries(consumer_id=consumer_id, limit=limit))

    def iterate_time_entries(self, consumer_id=None, limit=None):
        """Yield every time-entries record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_time_entries(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_time_entries(self, record_id, consumer_id=None):
        """Get one time-entries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "time-entries", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_time_entries(self, record, consumer_id=None):
        """Create a time-entries record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "time-entries", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_time_entries(self, record_id, record, consumer_id=None):
        """Update a time-entries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "time-entries", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_time_entries(self, record_id, consumer_id=None):
        """Void a time-entries record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "time-entries", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_time_entries(self, record_id, consumer_id=None):
        """Delete a time-entries record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "time-entries", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_time_entries(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many time-entries records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "time-entries", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_tracking_categories(self, consumer_id=None, limit=None, cursor=None):
        """List one page of tracking-categories records."""
        return self._client_call("dispatch", self._dispatch_body(
            "tracking-categories", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_tracking_categories(self, consumer_id=None, limit=None):
        """Fetch every tracking-categories record, following cursors."""
        return list(self.iterate_tracking_categories(consumer_id=consumer_id, limit=limit))

    def iterate_tracking_categories(self, consumer_id=None, limit=None):
        """Yield every tracking-categories record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_tracking_categories(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_tracking_categories(self, record_id, consumer_id=None):
        """Get one tracking-categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "tracking-categories", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_tracking_categories(self, record, consumer_id=None):
        """Create a tracking-categories record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "tracking-categories", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_tracking_categories(self, record_id, record, consumer_id=None):
        """Update a tracking-categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "tracking-categories", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_tracking_categories(self, record_id, consumer_id=None):
        """Void a tracking-categories record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "tracking-categories", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_tracking_categories(self, record_id, consumer_id=None):
        """Delete a tracking-categories record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "tracking-categories", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_tracking_categories(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many tracking-categories records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "tracking-categories", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_trial_balance(self, consumer_id=None, limit=None, cursor=None):
        """List one page of trial-balance records."""
        return self._client_call("dispatch", self._dispatch_body(
            "trial-balance", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_trial_balance(self, consumer_id=None, limit=None):
        """Fetch every trial-balance record, following cursors."""
        return list(self.iterate_trial_balance(consumer_id=consumer_id, limit=limit))

    def iterate_trial_balance(self, consumer_id=None, limit=None):
        """Yield every trial-balance record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_trial_balance(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_trial_balance(self, record_id, consumer_id=None):
        """Get one trial-balance record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "trial-balance", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_trial_balance(self, record, consumer_id=None):
        """Create a trial-balance record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "trial-balance", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_trial_balance(self, record_id, record, consumer_id=None):
        """Update a trial-balance record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "trial-balance", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_trial_balance(self, record_id, consumer_id=None):
        """Void a trial-balance record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "trial-balance", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_trial_balance(self, record_id, consumer_id=None):
        """Delete a trial-balance record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "trial-balance", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_trial_balance(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many trial-balance records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "trial-balance", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_vendors(self, consumer_id=None, limit=None, cursor=None):
        """List one page of vendors records."""
        return self._client_call("dispatch", self._dispatch_body(
            "vendors", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_vendors(self, consumer_id=None, limit=None):
        """Fetch every vendors record, following cursors."""
        return list(self.iterate_vendors(consumer_id=consumer_id, limit=limit))

    def iterate_vendors(self, consumer_id=None, limit=None):
        """Yield every vendors record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_vendors(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_vendors(self, record_id, consumer_id=None):
        """Get one vendors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "vendors", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_vendors(self, record, consumer_id=None):
        """Create a vendors record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "vendors", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_vendors(self, record_id, record, consumer_id=None):
        """Update a vendors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "vendors", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_vendors(self, record_id, consumer_id=None):
        """Void a vendors record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "vendors", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_vendors(self, record_id, consumer_id=None):
        """Delete a vendors record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "vendors", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_vendors(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many vendors records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "vendors", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_items(self, consumer_id=None, limit=None, cursor=None):
        """List one page of items records."""
        return self._client_call("dispatch", self._dispatch_body(
            "items", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_items(self, consumer_id=None, limit=None):
        """Fetch every items record, following cursors."""
        return list(self.iterate_items(consumer_id=consumer_id, limit=limit))

    def iterate_items(self, consumer_id=None, limit=None):
        """Yield every items record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_items(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_items(self, record_id, consumer_id=None):
        """Get one items record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "items", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_items(self, record, consumer_id=None):
        """Create a items record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "items", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_items(self, record_id, record, consumer_id=None):
        """Update a items record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "items", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_items(self, record_id, consumer_id=None):
        """Void a items record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "items", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_items(self, record_id, consumer_id=None):
        """Delete a items record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "items", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_items(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many items records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "items", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_connections(self, consumer_id=None, limit=None, cursor=None):
        """List one page of connections records."""
        return self._client_call("dispatch", self._dispatch_body(
            "connections", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_connections(self, consumer_id=None, limit=None):
        """Fetch every connections record, following cursors."""
        return list(self.iterate_connections(consumer_id=consumer_id, limit=limit))

    def iterate_connections(self, consumer_id=None, limit=None):
        """Yield every connections record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_connections(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_connections(self, record_id, consumer_id=None):
        """Get one connections record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "connections", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_connections(self, record, consumer_id=None):
        """Create a connections record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "connections", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_connections(self, record_id, record, consumer_id=None):
        """Update a connections record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "connections", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_connections(self, record_id, consumer_id=None):
        """Void a connections record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "connections", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_connections(self, record_id, consumer_id=None):
        """Delete a connections record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "connections", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_connections(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many connections records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "connections", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_organisations(self, consumer_id=None, limit=None, cursor=None):
        """List one page of organisations records."""
        return self._client_call("dispatch", self._dispatch_body(
            "organisations", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_organisations(self, consumer_id=None, limit=None):
        """Fetch every organisations record, following cursors."""
        return list(self.iterate_organisations(consumer_id=consumer_id, limit=limit))

    def iterate_organisations(self, consumer_id=None, limit=None):
        """Yield every organisations record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_organisations(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_organisations(self, record_id, consumer_id=None):
        """Get one organisations record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "organisations", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_organisations(self, record, consumer_id=None):
        """Create a organisations record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "organisations", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_organisations(self, record_id, record, consumer_id=None):
        """Update a organisations record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "organisations", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_organisations(self, record_id, consumer_id=None):
        """Void a organisations record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "organisations", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_organisations(self, record_id, consumer_id=None):
        """Delete a organisations record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "organisations", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_organisations(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many organisations records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "organisations", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)

    def list_contacts(self, consumer_id=None, limit=None, cursor=None):
        """List one page of contacts records."""
        return self._client_call("dispatch", self._dispatch_body(
            "contacts", "list", consumer_id=consumer_id, limit=limit, cursor=cursor),
            consumer_id=consumer_id)

    def list_all_contacts(self, consumer_id=None, limit=None):
        """Fetch every contacts record, following cursors."""
        return list(self.iterate_contacts(consumer_id=consumer_id, limit=limit))

    def iterate_contacts(self, consumer_id=None, limit=None):
        """Yield every contacts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_contacts(consumer_id=consumer_id, limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_contacts(self, record_id, consumer_id=None):
        """Get one contacts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "contacts", "get", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def create_contacts(self, record, consumer_id=None):
        """Create a contacts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._dispatch_body(
            "contacts", "create", consumer_id=consumer_id, record=record),
            consumer_id=consumer_id)

    def update_contacts(self, record_id, record, consumer_id=None):
        """Update a contacts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "contacts", "update", consumer_id=consumer_id, record=record,
            record_id=record_id), consumer_id=consumer_id)

    def void_contacts(self, record_id, consumer_id=None):
        """Void a contacts record by ID."""
        return self._client_call("dispatch", self._dispatch_body(
            "contacts", "void", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def delete_contacts(self, record_id, consumer_id=None):
        """Delete a contacts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._dispatch_body(
            "contacts", "delete", consumer_id=consumer_id, record_id=record_id),
            consumer_id=consumer_id)

    def batch_contacts(self, records, item_operation="create", consumer_id=None):
        """Run one operation over many contacts records in a single dispatch."""
        return self._client_call("dispatch", self._dispatch_body(
            "contacts", "batch", consumer_id=consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=consumer_id)


class BoundOdooConsumer:
    """A Odoo client bound to one end user (consumer)."""

    def __init__(self, client, consumer_id):
        self._client = client
        self._consumer_id = consumer_id

    def _client_call(self, _kind, body, consumer_id=None):
        return self._client.dispatch_raw(body, consumer_id=self._consumer_id)

    def dispatch(self, resource, operation, **fields):
        return self._client.dispatch(resource, operation,
                                     consumer_id=self._consumer_id, **fields)

    def list_accounts(self, limit=None, cursor=None):
        """List one page of accounts records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "accounts", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_accounts(self, limit=None):
        """Fetch every accounts record, following cursors."""
        return list(self.iterate_accounts(limit=limit))

    def iterate_accounts(self, limit=None):
        """Yield every accounts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_accounts(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_accounts(self, record_id):
        """Get one accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "accounts", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_accounts(self, record):
        """Create a accounts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "accounts", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_accounts(self, record_id, record):
        """Update a accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "accounts", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_accounts(self, record_id):
        """Void a accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "accounts", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_accounts(self, record_id):
        """Delete a accounts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "accounts", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_accounts(self, records, item_operation="create"):
        """Run one operation over many accounts records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "accounts", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_aged_creditors(self, limit=None, cursor=None):
        """List one page of aged-creditors records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-creditors", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_aged_creditors(self, limit=None):
        """Fetch every aged-creditors record, following cursors."""
        return list(self.iterate_aged_creditors(limit=limit))

    def iterate_aged_creditors(self, limit=None):
        """Yield every aged-creditors record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_aged_creditors(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_aged_creditors(self, record_id):
        """Get one aged-creditors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-creditors", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_aged_creditors(self, record):
        """Create a aged-creditors record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-creditors", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_aged_creditors(self, record_id, record):
        """Update a aged-creditors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-creditors", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_aged_creditors(self, record_id):
        """Void a aged-creditors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-creditors", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_aged_creditors(self, record_id):
        """Delete a aged-creditors record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-creditors", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_aged_creditors(self, records, item_operation="create"):
        """Run one operation over many aged-creditors records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-creditors", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_aged_debtors(self, limit=None, cursor=None):
        """List one page of aged-debtors records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-debtors", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_aged_debtors(self, limit=None):
        """Fetch every aged-debtors record, following cursors."""
        return list(self.iterate_aged_debtors(limit=limit))

    def iterate_aged_debtors(self, limit=None):
        """Yield every aged-debtors record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_aged_debtors(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_aged_debtors(self, record_id):
        """Get one aged-debtors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-debtors", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_aged_debtors(self, record):
        """Create a aged-debtors record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-debtors", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_aged_debtors(self, record_id, record):
        """Update a aged-debtors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-debtors", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_aged_debtors(self, record_id):
        """Void a aged-debtors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-debtors", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_aged_debtors(self, record_id):
        """Delete a aged-debtors record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-debtors", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_aged_debtors(self, records, item_operation="create"):
        """Run one operation over many aged-debtors records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "aged-debtors", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_attachments(self, limit=None, cursor=None):
        """List one page of attachments records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "attachments", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_attachments(self, limit=None):
        """Fetch every attachments record, following cursors."""
        return list(self.iterate_attachments(limit=limit))

    def iterate_attachments(self, limit=None):
        """Yield every attachments record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_attachments(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_attachments(self, record_id):
        """Get one attachments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "attachments", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_attachments(self, record):
        """Create a attachments record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "attachments", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_attachments(self, record_id, record):
        """Update a attachments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "attachments", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_attachments(self, record_id):
        """Void a attachments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "attachments", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_attachments(self, record_id):
        """Delete a attachments record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "attachments", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_attachments(self, records, item_operation="create"):
        """Run one operation over many attachments records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "attachments", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_balance_sheet(self, limit=None, cursor=None):
        """List one page of balance-sheet records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "balance-sheet", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_balance_sheet(self, limit=None):
        """Fetch every balance-sheet record, following cursors."""
        return list(self.iterate_balance_sheet(limit=limit))

    def iterate_balance_sheet(self, limit=None):
        """Yield every balance-sheet record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_balance_sheet(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_balance_sheet(self, record_id):
        """Get one balance-sheet record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "balance-sheet", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_balance_sheet(self, record):
        """Create a balance-sheet record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "balance-sheet", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_balance_sheet(self, record_id, record):
        """Update a balance-sheet record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "balance-sheet", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_balance_sheet(self, record_id):
        """Void a balance-sheet record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "balance-sheet", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_balance_sheet(self, record_id):
        """Delete a balance-sheet record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "balance-sheet", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_balance_sheet(self, records, item_operation="create"):
        """Run one operation over many balance-sheet records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "balance-sheet", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_bank_accounts(self, limit=None, cursor=None):
        """List one page of bank-accounts records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-accounts", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_bank_accounts(self, limit=None):
        """Fetch every bank-accounts record, following cursors."""
        return list(self.iterate_bank_accounts(limit=limit))

    def iterate_bank_accounts(self, limit=None):
        """Yield every bank-accounts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bank_accounts(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bank_accounts(self, record_id):
        """Get one bank-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-accounts", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_bank_accounts(self, record):
        """Create a bank-accounts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-accounts", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_bank_accounts(self, record_id, record):
        """Update a bank-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-accounts", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_bank_accounts(self, record_id):
        """Void a bank-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-accounts", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_bank_accounts(self, record_id):
        """Delete a bank-accounts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-accounts", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_bank_accounts(self, records, item_operation="create"):
        """Run one operation over many bank-accounts records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-accounts", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_bank_feed_accounts(self, limit=None, cursor=None):
        """List one page of bank-feed-accounts records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-accounts", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_bank_feed_accounts(self, limit=None):
        """Fetch every bank-feed-accounts record, following cursors."""
        return list(self.iterate_bank_feed_accounts(limit=limit))

    def iterate_bank_feed_accounts(self, limit=None):
        """Yield every bank-feed-accounts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bank_feed_accounts(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bank_feed_accounts(self, record_id):
        """Get one bank-feed-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-accounts", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_bank_feed_accounts(self, record):
        """Create a bank-feed-accounts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-accounts", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_bank_feed_accounts(self, record_id, record):
        """Update a bank-feed-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-accounts", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_bank_feed_accounts(self, record_id):
        """Void a bank-feed-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-accounts", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_bank_feed_accounts(self, record_id):
        """Delete a bank-feed-accounts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-accounts", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_bank_feed_accounts(self, records, item_operation="create"):
        """Run one operation over many bank-feed-accounts records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-accounts", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_bank_feed_statements(self, limit=None, cursor=None):
        """List one page of bank-feed-statements records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-statements", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_bank_feed_statements(self, limit=None):
        """Fetch every bank-feed-statements record, following cursors."""
        return list(self.iterate_bank_feed_statements(limit=limit))

    def iterate_bank_feed_statements(self, limit=None):
        """Yield every bank-feed-statements record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bank_feed_statements(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bank_feed_statements(self, record_id):
        """Get one bank-feed-statements record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-statements", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_bank_feed_statements(self, record):
        """Create a bank-feed-statements record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-statements", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_bank_feed_statements(self, record_id, record):
        """Update a bank-feed-statements record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-statements", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_bank_feed_statements(self, record_id):
        """Void a bank-feed-statements record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-statements", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_bank_feed_statements(self, record_id):
        """Delete a bank-feed-statements record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-statements", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_bank_feed_statements(self, records, item_operation="create"):
        """Run one operation over many bank-feed-statements records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bank-feed-statements", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_bill_credit_notes(self, limit=None, cursor=None):
        """List one page of bill-credit-notes records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-credit-notes", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_bill_credit_notes(self, limit=None):
        """Fetch every bill-credit-notes record, following cursors."""
        return list(self.iterate_bill_credit_notes(limit=limit))

    def iterate_bill_credit_notes(self, limit=None):
        """Yield every bill-credit-notes record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bill_credit_notes(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bill_credit_notes(self, record_id):
        """Get one bill-credit-notes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-credit-notes", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_bill_credit_notes(self, record):
        """Create a bill-credit-notes record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-credit-notes", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_bill_credit_notes(self, record_id, record):
        """Update a bill-credit-notes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-credit-notes", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_bill_credit_notes(self, record_id):
        """Void a bill-credit-notes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-credit-notes", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_bill_credit_notes(self, record_id):
        """Delete a bill-credit-notes record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-credit-notes", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_bill_credit_notes(self, records, item_operation="create"):
        """Run one operation over many bill-credit-notes records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-credit-notes", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_bill_payments(self, limit=None, cursor=None):
        """List one page of bill-payments records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-payments", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_bill_payments(self, limit=None):
        """Fetch every bill-payments record, following cursors."""
        return list(self.iterate_bill_payments(limit=limit))

    def iterate_bill_payments(self, limit=None):
        """Yield every bill-payments record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bill_payments(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bill_payments(self, record_id):
        """Get one bill-payments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-payments", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_bill_payments(self, record):
        """Create a bill-payments record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-payments", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_bill_payments(self, record_id, record):
        """Update a bill-payments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-payments", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_bill_payments(self, record_id):
        """Void a bill-payments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-payments", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_bill_payments(self, record_id):
        """Delete a bill-payments record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-payments", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_bill_payments(self, records, item_operation="create"):
        """Run one operation over many bill-payments records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bill-payments", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_bills(self, limit=None, cursor=None):
        """List one page of bills records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bills", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_bills(self, limit=None):
        """Fetch every bills record, following cursors."""
        return list(self.iterate_bills(limit=limit))

    def iterate_bills(self, limit=None):
        """Yield every bills record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_bills(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_bills(self, record_id):
        """Get one bills record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bills", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_bills(self, record):
        """Create a bills record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bills", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_bills(self, record_id, record):
        """Update a bills record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bills", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_bills(self, record_id):
        """Void a bills record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bills", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_bills(self, record_id):
        """Delete a bills record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bills", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_bills(self, records, item_operation="create"):
        """Run one operation over many bills records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "bills", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_categories(self, limit=None, cursor=None):
        """List one page of categories records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "categories", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_categories(self, limit=None):
        """Fetch every categories record, following cursors."""
        return list(self.iterate_categories(limit=limit))

    def iterate_categories(self, limit=None):
        """Yield every categories record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_categories(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_categories(self, record_id):
        """Get one categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "categories", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_categories(self, record):
        """Create a categories record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "categories", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_categories(self, record_id, record):
        """Update a categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "categories", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_categories(self, record_id):
        """Void a categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "categories", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_categories(self, record_id):
        """Delete a categories record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "categories", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_categories(self, records, item_operation="create"):
        """Run one operation over many categories records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "categories", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_companies(self, limit=None, cursor=None):
        """List one page of companies records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "companies", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_companies(self, limit=None):
        """Fetch every companies record, following cursors."""
        return list(self.iterate_companies(limit=limit))

    def iterate_companies(self, limit=None):
        """Yield every companies record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_companies(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_companies(self, record_id):
        """Get one companies record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "companies", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_companies(self, record):
        """Create a companies record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "companies", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_companies(self, record_id, record):
        """Update a companies record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "companies", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_companies(self, record_id):
        """Void a companies record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "companies", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_companies(self, record_id):
        """Delete a companies record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "companies", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_companies(self, records, item_operation="create"):
        """Run one operation over many companies records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "companies", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_company_info(self, limit=None, cursor=None):
        """List one page of company-info records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "company-info", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_company_info(self, limit=None):
        """Fetch every company-info record, following cursors."""
        return list(self.iterate_company_info(limit=limit))

    def iterate_company_info(self, limit=None):
        """Yield every company-info record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_company_info(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_company_info(self, record_id):
        """Get one company-info record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "company-info", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_company_info(self, record):
        """Create a company-info record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "company-info", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_company_info(self, record_id, record):
        """Update a company-info record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "company-info", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_company_info(self, record_id):
        """Void a company-info record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "company-info", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_company_info(self, record_id):
        """Delete a company-info record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "company-info", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_company_info(self, records, item_operation="create"):
        """Run one operation over many company-info records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "company-info", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_credit_notes(self, limit=None, cursor=None):
        """List one page of credit-notes records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "credit-notes", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_credit_notes(self, limit=None):
        """Fetch every credit-notes record, following cursors."""
        return list(self.iterate_credit_notes(limit=limit))

    def iterate_credit_notes(self, limit=None):
        """Yield every credit-notes record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_credit_notes(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_credit_notes(self, record_id):
        """Get one credit-notes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "credit-notes", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_credit_notes(self, record):
        """Create a credit-notes record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "credit-notes", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_credit_notes(self, record_id, record):
        """Update a credit-notes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "credit-notes", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_credit_notes(self, record_id):
        """Void a credit-notes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "credit-notes", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_credit_notes(self, record_id):
        """Delete a credit-notes record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "credit-notes", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_credit_notes(self, records, item_operation="create"):
        """Run one operation over many credit-notes records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "credit-notes", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_customers(self, limit=None, cursor=None):
        """List one page of customers records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "customers", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_customers(self, limit=None):
        """Fetch every customers record, following cursors."""
        return list(self.iterate_customers(limit=limit))

    def iterate_customers(self, limit=None):
        """Yield every customers record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_customers(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_customers(self, record_id):
        """Get one customers record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "customers", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_customers(self, record):
        """Create a customers record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "customers", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_customers(self, record_id, record):
        """Update a customers record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "customers", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_customers(self, record_id):
        """Void a customers record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "customers", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_customers(self, record_id):
        """Delete a customers record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "customers", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_customers(self, records, item_operation="create"):
        """Run one operation over many customers records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "customers", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_departments(self, limit=None, cursor=None):
        """List one page of departments records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "departments", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_departments(self, limit=None):
        """Fetch every departments record, following cursors."""
        return list(self.iterate_departments(limit=limit))

    def iterate_departments(self, limit=None):
        """Yield every departments record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_departments(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_departments(self, record_id):
        """Get one departments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "departments", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_departments(self, record):
        """Create a departments record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "departments", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_departments(self, record_id, record):
        """Update a departments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "departments", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_departments(self, record_id):
        """Void a departments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "departments", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_departments(self, record_id):
        """Delete a departments record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "departments", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_departments(self, records, item_operation="create"):
        """Run one operation over many departments records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "departments", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_employees(self, limit=None, cursor=None):
        """List one page of employees records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "employees", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_employees(self, limit=None):
        """Fetch every employees record, following cursors."""
        return list(self.iterate_employees(limit=limit))

    def iterate_employees(self, limit=None):
        """Yield every employees record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_employees(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_employees(self, record_id):
        """Get one employees record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "employees", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_employees(self, record):
        """Create a employees record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "employees", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_employees(self, record_id, record):
        """Update a employees record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "employees", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_employees(self, record_id):
        """Void a employees record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "employees", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_employees(self, record_id):
        """Delete a employees record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "employees", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_employees(self, records, item_operation="create"):
        """Run one operation over many employees records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "employees", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_expense_categories(self, limit=None, cursor=None):
        """List one page of expense-categories records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-categories", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_expense_categories(self, limit=None):
        """Fetch every expense-categories record, following cursors."""
        return list(self.iterate_expense_categories(limit=limit))

    def iterate_expense_categories(self, limit=None):
        """Yield every expense-categories record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_expense_categories(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_expense_categories(self, record_id):
        """Get one expense-categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-categories", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_expense_categories(self, record):
        """Create a expense-categories record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-categories", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_expense_categories(self, record_id, record):
        """Update a expense-categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-categories", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_expense_categories(self, record_id):
        """Void a expense-categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-categories", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_expense_categories(self, record_id):
        """Delete a expense-categories record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-categories", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_expense_categories(self, records, item_operation="create"):
        """Run one operation over many expense-categories records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-categories", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_expense_reports(self, limit=None, cursor=None):
        """List one page of expense-reports records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-reports", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_expense_reports(self, limit=None):
        """Fetch every expense-reports record, following cursors."""
        return list(self.iterate_expense_reports(limit=limit))

    def iterate_expense_reports(self, limit=None):
        """Yield every expense-reports record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_expense_reports(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_expense_reports(self, record_id):
        """Get one expense-reports record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-reports", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_expense_reports(self, record):
        """Create a expense-reports record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-reports", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_expense_reports(self, record_id, record):
        """Update a expense-reports record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-reports", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_expense_reports(self, record_id):
        """Void a expense-reports record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-reports", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_expense_reports(self, record_id):
        """Delete a expense-reports record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-reports", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_expense_reports(self, records, item_operation="create"):
        """Run one operation over many expense-reports records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expense-reports", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_expenses(self, limit=None, cursor=None):
        """List one page of expenses records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expenses", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_expenses(self, limit=None):
        """Fetch every expenses record, following cursors."""
        return list(self.iterate_expenses(limit=limit))

    def iterate_expenses(self, limit=None):
        """Yield every expenses record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_expenses(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_expenses(self, record_id):
        """Get one expenses record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expenses", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_expenses(self, record):
        """Create a expenses record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expenses", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_expenses(self, record_id, record):
        """Update a expenses record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expenses", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_expenses(self, record_id):
        """Void a expenses record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expenses", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_expenses(self, record_id):
        """Delete a expenses record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expenses", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_expenses(self, records, item_operation="create"):
        """Run one operation over many expenses records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "expenses", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_fiscal_periods(self, limit=None, cursor=None):
        """List one page of fiscal-periods records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "fiscal-periods", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_fiscal_periods(self, limit=None):
        """Fetch every fiscal-periods record, following cursors."""
        return list(self.iterate_fiscal_periods(limit=limit))

    def iterate_fiscal_periods(self, limit=None):
        """Yield every fiscal-periods record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_fiscal_periods(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_fiscal_periods(self, record_id):
        """Get one fiscal-periods record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "fiscal-periods", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_fiscal_periods(self, record):
        """Create a fiscal-periods record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "fiscal-periods", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_fiscal_periods(self, record_id, record):
        """Update a fiscal-periods record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "fiscal-periods", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_fiscal_periods(self, record_id):
        """Void a fiscal-periods record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "fiscal-periods", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_fiscal_periods(self, record_id):
        """Delete a fiscal-periods record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "fiscal-periods", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_fiscal_periods(self, records, item_operation="create"):
        """Run one operation over many fiscal-periods records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "fiscal-periods", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_general_ledger_transactions(self, limit=None, cursor=None):
        """List one page of general-ledger-transactions records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "general-ledger-transactions", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_general_ledger_transactions(self, limit=None):
        """Fetch every general-ledger-transactions record, following cursors."""
        return list(self.iterate_general_ledger_transactions(limit=limit))

    def iterate_general_ledger_transactions(self, limit=None):
        """Yield every general-ledger-transactions record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_general_ledger_transactions(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_general_ledger_transactions(self, record_id):
        """Get one general-ledger-transactions record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "general-ledger-transactions", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_general_ledger_transactions(self, record):
        """Create a general-ledger-transactions record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "general-ledger-transactions", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_general_ledger_transactions(self, record_id, record):
        """Update a general-ledger-transactions record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "general-ledger-transactions", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_general_ledger_transactions(self, record_id):
        """Void a general-ledger-transactions record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "general-ledger-transactions", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_general_ledger_transactions(self, record_id):
        """Delete a general-ledger-transactions record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "general-ledger-transactions", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_general_ledger_transactions(self, records, item_operation="create"):
        """Run one operation over many general-ledger-transactions records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "general-ledger-transactions", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_goods_receipts(self, limit=None, cursor=None):
        """List one page of goods-receipts records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "goods-receipts", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_goods_receipts(self, limit=None):
        """Fetch every goods-receipts record, following cursors."""
        return list(self.iterate_goods_receipts(limit=limit))

    def iterate_goods_receipts(self, limit=None):
        """Yield every goods-receipts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_goods_receipts(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_goods_receipts(self, record_id):
        """Get one goods-receipts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "goods-receipts", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_goods_receipts(self, record):
        """Create a goods-receipts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "goods-receipts", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_goods_receipts(self, record_id, record):
        """Update a goods-receipts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "goods-receipts", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_goods_receipts(self, record_id):
        """Void a goods-receipts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "goods-receipts", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_goods_receipts(self, record_id):
        """Delete a goods-receipts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "goods-receipts", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_goods_receipts(self, records, item_operation="create"):
        """Run one operation over many goods-receipts records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "goods-receipts", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_invoice_items(self, limit=None, cursor=None):
        """List one page of invoice-items records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoice-items", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_invoice_items(self, limit=None):
        """Fetch every invoice-items record, following cursors."""
        return list(self.iterate_invoice_items(limit=limit))

    def iterate_invoice_items(self, limit=None):
        """Yield every invoice-items record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_invoice_items(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_invoice_items(self, record_id):
        """Get one invoice-items record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoice-items", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_invoice_items(self, record):
        """Create a invoice-items record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoice-items", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_invoice_items(self, record_id, record):
        """Update a invoice-items record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoice-items", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_invoice_items(self, record_id):
        """Void a invoice-items record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoice-items", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_invoice_items(self, record_id):
        """Delete a invoice-items record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoice-items", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_invoice_items(self, records, item_operation="create"):
        """Run one operation over many invoice-items records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoice-items", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_invoices(self, limit=None, cursor=None):
        """List one page of invoices records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoices", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_invoices(self, limit=None):
        """Fetch every invoices record, following cursors."""
        return list(self.iterate_invoices(limit=limit))

    def iterate_invoices(self, limit=None):
        """Yield every invoices record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_invoices(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_invoices(self, record_id):
        """Get one invoices record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoices", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_invoices(self, record):
        """Create a invoices record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoices", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_invoices(self, record_id, record):
        """Update a invoices record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoices", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_invoices(self, record_id):
        """Void a invoices record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoices", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_invoices(self, record_id):
        """Delete a invoices record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoices", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_invoices(self, records, item_operation="create"):
        """Run one operation over many invoices records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "invoices", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_journal_entries(self, limit=None, cursor=None):
        """List one page of journal-entries records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journal-entries", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_journal_entries(self, limit=None):
        """Fetch every journal-entries record, following cursors."""
        return list(self.iterate_journal_entries(limit=limit))

    def iterate_journal_entries(self, limit=None):
        """Yield every journal-entries record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_journal_entries(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_journal_entries(self, record_id):
        """Get one journal-entries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journal-entries", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_journal_entries(self, record):
        """Create a journal-entries record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journal-entries", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_journal_entries(self, record_id, record):
        """Update a journal-entries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journal-entries", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_journal_entries(self, record_id):
        """Void a journal-entries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journal-entries", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_journal_entries(self, record_id):
        """Delete a journal-entries record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journal-entries", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_journal_entries(self, records, item_operation="create"):
        """Run one operation over many journal-entries records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journal-entries", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_journals(self, limit=None, cursor=None):
        """List one page of journals records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journals", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_journals(self, limit=None):
        """Fetch every journals record, following cursors."""
        return list(self.iterate_journals(limit=limit))

    def iterate_journals(self, limit=None):
        """Yield every journals record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_journals(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_journals(self, record_id):
        """Get one journals record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journals", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_journals(self, record):
        """Create a journals record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journals", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_journals(self, record_id, record):
        """Update a journals record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journals", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_journals(self, record_id):
        """Void a journals record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journals", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_journals(self, record_id):
        """Delete a journals record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journals", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_journals(self, records, item_operation="create"):
        """Run one operation over many journals records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "journals", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_ledger_accounts(self, limit=None, cursor=None):
        """List one page of ledger-accounts records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "ledger-accounts", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_ledger_accounts(self, limit=None):
        """Fetch every ledger-accounts record, following cursors."""
        return list(self.iterate_ledger_accounts(limit=limit))

    def iterate_ledger_accounts(self, limit=None):
        """Yield every ledger-accounts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_ledger_accounts(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_ledger_accounts(self, record_id):
        """Get one ledger-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "ledger-accounts", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_ledger_accounts(self, record):
        """Create a ledger-accounts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "ledger-accounts", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_ledger_accounts(self, record_id, record):
        """Update a ledger-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "ledger-accounts", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_ledger_accounts(self, record_id):
        """Void a ledger-accounts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "ledger-accounts", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_ledger_accounts(self, record_id):
        """Delete a ledger-accounts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "ledger-accounts", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_ledger_accounts(self, records, item_operation="create"):
        """Run one operation over many ledger-accounts records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "ledger-accounts", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_locations(self, limit=None, cursor=None):
        """List one page of locations records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "locations", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_locations(self, limit=None):
        """Fetch every locations record, following cursors."""
        return list(self.iterate_locations(limit=limit))

    def iterate_locations(self, limit=None):
        """Yield every locations record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_locations(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_locations(self, record_id):
        """Get one locations record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "locations", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_locations(self, record):
        """Create a locations record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "locations", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_locations(self, record_id, record):
        """Update a locations record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "locations", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_locations(self, record_id):
        """Void a locations record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "locations", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_locations(self, record_id):
        """Delete a locations record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "locations", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_locations(self, records, item_operation="create"):
        """Run one operation over many locations records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "locations", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_payment_methods(self, limit=None, cursor=None):
        """List one page of payment-methods records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payment-methods", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_payment_methods(self, limit=None):
        """Fetch every payment-methods record, following cursors."""
        return list(self.iterate_payment_methods(limit=limit))

    def iterate_payment_methods(self, limit=None):
        """Yield every payment-methods record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_payment_methods(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_payment_methods(self, record_id):
        """Get one payment-methods record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payment-methods", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_payment_methods(self, record):
        """Create a payment-methods record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payment-methods", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_payment_methods(self, record_id, record):
        """Update a payment-methods record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payment-methods", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_payment_methods(self, record_id):
        """Void a payment-methods record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payment-methods", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_payment_methods(self, record_id):
        """Delete a payment-methods record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payment-methods", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_payment_methods(self, records, item_operation="create"):
        """Run one operation over many payment-methods records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payment-methods", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_payments(self, limit=None, cursor=None):
        """List one page of payments records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payments", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_payments(self, limit=None):
        """Fetch every payments record, following cursors."""
        return list(self.iterate_payments(limit=limit))

    def iterate_payments(self, limit=None):
        """Yield every payments record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_payments(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_payments(self, record_id):
        """Get one payments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payments", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_payments(self, record):
        """Create a payments record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payments", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_payments(self, record_id, record):
        """Update a payments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payments", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_payments(self, record_id):
        """Void a payments record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payments", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_payments(self, record_id):
        """Delete a payments record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payments", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_payments(self, records, item_operation="create"):
        """Run one operation over many payments records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "payments", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_profit_and_loss(self, limit=None, cursor=None):
        """List one page of profit-and-loss records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "profit-and-loss", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_profit_and_loss(self, limit=None):
        """Fetch every profit-and-loss record, following cursors."""
        return list(self.iterate_profit_and_loss(limit=limit))

    def iterate_profit_and_loss(self, limit=None):
        """Yield every profit-and-loss record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_profit_and_loss(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_profit_and_loss(self, record_id):
        """Get one profit-and-loss record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "profit-and-loss", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_profit_and_loss(self, record):
        """Create a profit-and-loss record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "profit-and-loss", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_profit_and_loss(self, record_id, record):
        """Update a profit-and-loss record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "profit-and-loss", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_profit_and_loss(self, record_id):
        """Void a profit-and-loss record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "profit-and-loss", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_profit_and_loss(self, record_id):
        """Delete a profit-and-loss record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "profit-and-loss", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_profit_and_loss(self, records, item_operation="create"):
        """Run one operation over many profit-and-loss records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "profit-and-loss", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_projects(self, limit=None, cursor=None):
        """List one page of projects records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "projects", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_projects(self, limit=None):
        """Fetch every projects record, following cursors."""
        return list(self.iterate_projects(limit=limit))

    def iterate_projects(self, limit=None):
        """Yield every projects record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_projects(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_projects(self, record_id):
        """Get one projects record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "projects", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_projects(self, record):
        """Create a projects record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "projects", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_projects(self, record_id, record):
        """Update a projects record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "projects", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_projects(self, record_id):
        """Void a projects record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "projects", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_projects(self, record_id):
        """Delete a projects record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "projects", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_projects(self, records, item_operation="create"):
        """Run one operation over many projects records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "projects", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_purchase_orders(self, limit=None, cursor=None):
        """List one page of purchase-orders records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "purchase-orders", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_purchase_orders(self, limit=None):
        """Fetch every purchase-orders record, following cursors."""
        return list(self.iterate_purchase_orders(limit=limit))

    def iterate_purchase_orders(self, limit=None):
        """Yield every purchase-orders record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_purchase_orders(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_purchase_orders(self, record_id):
        """Get one purchase-orders record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "purchase-orders", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_purchase_orders(self, record):
        """Create a purchase-orders record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "purchase-orders", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_purchase_orders(self, record_id, record):
        """Update a purchase-orders record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "purchase-orders", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_purchase_orders(self, record_id):
        """Void a purchase-orders record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "purchase-orders", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_purchase_orders(self, record_id):
        """Delete a purchase-orders record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "purchase-orders", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_purchase_orders(self, records, item_operation="create"):
        """Run one operation over many purchase-orders records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "purchase-orders", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_quotes(self, limit=None, cursor=None):
        """List one page of quotes records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "quotes", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_quotes(self, limit=None):
        """Fetch every quotes record, following cursors."""
        return list(self.iterate_quotes(limit=limit))

    def iterate_quotes(self, limit=None):
        """Yield every quotes record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_quotes(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_quotes(self, record_id):
        """Get one quotes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "quotes", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_quotes(self, record):
        """Create a quotes record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "quotes", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_quotes(self, record_id, record):
        """Update a quotes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "quotes", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_quotes(self, record_id):
        """Void a quotes record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "quotes", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_quotes(self, record_id):
        """Delete a quotes record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "quotes", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_quotes(self, records, item_operation="create"):
        """Run one operation over many quotes records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "quotes", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_refunds(self, limit=None, cursor=None):
        """List one page of refunds records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "refunds", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_refunds(self, limit=None):
        """Fetch every refunds record, following cursors."""
        return list(self.iterate_refunds(limit=limit))

    def iterate_refunds(self, limit=None):
        """Yield every refunds record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_refunds(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_refunds(self, record_id):
        """Get one refunds record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "refunds", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_refunds(self, record):
        """Create a refunds record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "refunds", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_refunds(self, record_id, record):
        """Update a refunds record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "refunds", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_refunds(self, record_id):
        """Void a refunds record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "refunds", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_refunds(self, record_id):
        """Delete a refunds record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "refunds", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_refunds(self, records, item_operation="create"):
        """Run one operation over many refunds records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "refunds", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_sales_orders(self, limit=None, cursor=None):
        """List one page of sales-orders records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-orders", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_sales_orders(self, limit=None):
        """Fetch every sales-orders record, following cursors."""
        return list(self.iterate_sales_orders(limit=limit))

    def iterate_sales_orders(self, limit=None):
        """Yield every sales-orders record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_sales_orders(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_sales_orders(self, record_id):
        """Get one sales-orders record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-orders", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_sales_orders(self, record):
        """Create a sales-orders record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-orders", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_sales_orders(self, record_id, record):
        """Update a sales-orders record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-orders", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_sales_orders(self, record_id):
        """Void a sales-orders record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-orders", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_sales_orders(self, record_id):
        """Delete a sales-orders record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-orders", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_sales_orders(self, records, item_operation="create"):
        """Run one operation over many sales-orders records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-orders", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_sales_receipts(self, limit=None, cursor=None):
        """List one page of sales-receipts records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-receipts", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_sales_receipts(self, limit=None):
        """Fetch every sales-receipts record, following cursors."""
        return list(self.iterate_sales_receipts(limit=limit))

    def iterate_sales_receipts(self, limit=None):
        """Yield every sales-receipts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_sales_receipts(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_sales_receipts(self, record_id):
        """Get one sales-receipts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-receipts", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_sales_receipts(self, record):
        """Create a sales-receipts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-receipts", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_sales_receipts(self, record_id, record):
        """Update a sales-receipts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-receipts", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_sales_receipts(self, record_id):
        """Void a sales-receipts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-receipts", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_sales_receipts(self, record_id):
        """Delete a sales-receipts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-receipts", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_sales_receipts(self, records, item_operation="create"):
        """Run one operation over many sales-receipts records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "sales-receipts", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_subsidiaries(self, limit=None, cursor=None):
        """List one page of subsidiaries records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "subsidiaries", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_subsidiaries(self, limit=None):
        """Fetch every subsidiaries record, following cursors."""
        return list(self.iterate_subsidiaries(limit=limit))

    def iterate_subsidiaries(self, limit=None):
        """Yield every subsidiaries record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_subsidiaries(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_subsidiaries(self, record_id):
        """Get one subsidiaries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "subsidiaries", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_subsidiaries(self, record):
        """Create a subsidiaries record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "subsidiaries", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_subsidiaries(self, record_id, record):
        """Update a subsidiaries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "subsidiaries", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_subsidiaries(self, record_id):
        """Void a subsidiaries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "subsidiaries", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_subsidiaries(self, record_id):
        """Delete a subsidiaries record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "subsidiaries", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_subsidiaries(self, records, item_operation="create"):
        """Run one operation over many subsidiaries records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "subsidiaries", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_suppliers(self, limit=None, cursor=None):
        """List one page of suppliers records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "suppliers", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_suppliers(self, limit=None):
        """Fetch every suppliers record, following cursors."""
        return list(self.iterate_suppliers(limit=limit))

    def iterate_suppliers(self, limit=None):
        """Yield every suppliers record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_suppliers(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_suppliers(self, record_id):
        """Get one suppliers record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "suppliers", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_suppliers(self, record):
        """Create a suppliers record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "suppliers", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_suppliers(self, record_id, record):
        """Update a suppliers record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "suppliers", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_suppliers(self, record_id):
        """Void a suppliers record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "suppliers", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_suppliers(self, record_id):
        """Delete a suppliers record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "suppliers", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_suppliers(self, records, item_operation="create"):
        """Run one operation over many suppliers records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "suppliers", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_tax_rates(self, limit=None, cursor=None):
        """List one page of tax-rates records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tax-rates", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_tax_rates(self, limit=None):
        """Fetch every tax-rates record, following cursors."""
        return list(self.iterate_tax_rates(limit=limit))

    def iterate_tax_rates(self, limit=None):
        """Yield every tax-rates record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_tax_rates(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_tax_rates(self, record_id):
        """Get one tax-rates record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tax-rates", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_tax_rates(self, record):
        """Create a tax-rates record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tax-rates", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_tax_rates(self, record_id, record):
        """Update a tax-rates record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tax-rates", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_tax_rates(self, record_id):
        """Void a tax-rates record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tax-rates", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_tax_rates(self, record_id):
        """Delete a tax-rates record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tax-rates", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_tax_rates(self, records, item_operation="create"):
        """Run one operation over many tax-rates records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tax-rates", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_time_entries(self, limit=None, cursor=None):
        """List one page of time-entries records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "time-entries", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_time_entries(self, limit=None):
        """Fetch every time-entries record, following cursors."""
        return list(self.iterate_time_entries(limit=limit))

    def iterate_time_entries(self, limit=None):
        """Yield every time-entries record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_time_entries(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_time_entries(self, record_id):
        """Get one time-entries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "time-entries", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_time_entries(self, record):
        """Create a time-entries record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "time-entries", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_time_entries(self, record_id, record):
        """Update a time-entries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "time-entries", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_time_entries(self, record_id):
        """Void a time-entries record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "time-entries", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_time_entries(self, record_id):
        """Delete a time-entries record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "time-entries", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_time_entries(self, records, item_operation="create"):
        """Run one operation over many time-entries records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "time-entries", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_tracking_categories(self, limit=None, cursor=None):
        """List one page of tracking-categories records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tracking-categories", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_tracking_categories(self, limit=None):
        """Fetch every tracking-categories record, following cursors."""
        return list(self.iterate_tracking_categories(limit=limit))

    def iterate_tracking_categories(self, limit=None):
        """Yield every tracking-categories record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_tracking_categories(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_tracking_categories(self, record_id):
        """Get one tracking-categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tracking-categories", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_tracking_categories(self, record):
        """Create a tracking-categories record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tracking-categories", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_tracking_categories(self, record_id, record):
        """Update a tracking-categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tracking-categories", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_tracking_categories(self, record_id):
        """Void a tracking-categories record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tracking-categories", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_tracking_categories(self, record_id):
        """Delete a tracking-categories record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tracking-categories", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_tracking_categories(self, records, item_operation="create"):
        """Run one operation over many tracking-categories records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "tracking-categories", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_trial_balance(self, limit=None, cursor=None):
        """List one page of trial-balance records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "trial-balance", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_trial_balance(self, limit=None):
        """Fetch every trial-balance record, following cursors."""
        return list(self.iterate_trial_balance(limit=limit))

    def iterate_trial_balance(self, limit=None):
        """Yield every trial-balance record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_trial_balance(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_trial_balance(self, record_id):
        """Get one trial-balance record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "trial-balance", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_trial_balance(self, record):
        """Create a trial-balance record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "trial-balance", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_trial_balance(self, record_id, record):
        """Update a trial-balance record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "trial-balance", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_trial_balance(self, record_id):
        """Void a trial-balance record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "trial-balance", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_trial_balance(self, record_id):
        """Delete a trial-balance record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "trial-balance", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_trial_balance(self, records, item_operation="create"):
        """Run one operation over many trial-balance records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "trial-balance", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_vendors(self, limit=None, cursor=None):
        """List one page of vendors records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "vendors", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_vendors(self, limit=None):
        """Fetch every vendors record, following cursors."""
        return list(self.iterate_vendors(limit=limit))

    def iterate_vendors(self, limit=None):
        """Yield every vendors record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_vendors(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_vendors(self, record_id):
        """Get one vendors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "vendors", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_vendors(self, record):
        """Create a vendors record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "vendors", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_vendors(self, record_id, record):
        """Update a vendors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "vendors", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_vendors(self, record_id):
        """Void a vendors record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "vendors", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_vendors(self, record_id):
        """Delete a vendors record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "vendors", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_vendors(self, records, item_operation="create"):
        """Run one operation over many vendors records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "vendors", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_items(self, limit=None, cursor=None):
        """List one page of items records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "items", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_items(self, limit=None):
        """Fetch every items record, following cursors."""
        return list(self.iterate_items(limit=limit))

    def iterate_items(self, limit=None):
        """Yield every items record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_items(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_items(self, record_id):
        """Get one items record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "items", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_items(self, record):
        """Create a items record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "items", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_items(self, record_id, record):
        """Update a items record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "items", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_items(self, record_id):
        """Void a items record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "items", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_items(self, record_id):
        """Delete a items record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "items", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_items(self, records, item_operation="create"):
        """Run one operation over many items records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "items", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_connections(self, limit=None, cursor=None):
        """List one page of connections records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "connections", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_connections(self, limit=None):
        """Fetch every connections record, following cursors."""
        return list(self.iterate_connections(limit=limit))

    def iterate_connections(self, limit=None):
        """Yield every connections record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_connections(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_connections(self, record_id):
        """Get one connections record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "connections", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_connections(self, record):
        """Create a connections record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "connections", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_connections(self, record_id, record):
        """Update a connections record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "connections", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_connections(self, record_id):
        """Void a connections record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "connections", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_connections(self, record_id):
        """Delete a connections record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "connections", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_connections(self, records, item_operation="create"):
        """Run one operation over many connections records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "connections", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_organisations(self, limit=None, cursor=None):
        """List one page of organisations records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "organisations", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_organisations(self, limit=None):
        """Fetch every organisations record, following cursors."""
        return list(self.iterate_organisations(limit=limit))

    def iterate_organisations(self, limit=None):
        """Yield every organisations record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_organisations(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_organisations(self, record_id):
        """Get one organisations record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "organisations", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_organisations(self, record):
        """Create a organisations record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "organisations", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_organisations(self, record_id, record):
        """Update a organisations record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "organisations", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_organisations(self, record_id):
        """Void a organisations record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "organisations", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_organisations(self, record_id):
        """Delete a organisations record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "organisations", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_organisations(self, records, item_operation="create"):
        """Run one operation over many organisations records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "organisations", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

    def list_contacts(self, limit=None, cursor=None):
        """List one page of contacts records."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "contacts", "list", consumer_id=self._consumer_id, limit=limit, cursor=cursor),
            consumer_id=self._consumer_id)

    def list_all_contacts(self, limit=None):
        """Fetch every contacts record, following cursors."""
        return list(self.iterate_contacts(limit=limit))

    def iterate_contacts(self, limit=None):
        """Yield every contacts record across pages."""
        cursor = None
        seen = set()
        while True:
            page = self.list_contacts(limit=limit, cursor=cursor)
            data = page.get("data") or []
            for item in data:
                yield item
            pagination = page.get("pagination") or {}
            cursor = pagination.get("nextCursor") or page.get("nextCursor")
            if not data or not cursor or cursor in seen:
                return
            seen.add(cursor)

    def get_contacts(self, record_id):
        """Get one contacts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "contacts", "get", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def create_contacts(self, record):
        """Create a contacts record. Writes carry an idempotency key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "contacts", "create", consumer_id=self._consumer_id, record=record),
            consumer_id=self._consumer_id)

    def update_contacts(self, record_id, record):
        """Update a contacts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "contacts", "update", consumer_id=self._consumer_id, record=record,
            record_id=record_id), consumer_id=self._consumer_id)

    def void_contacts(self, record_id):
        """Void a contacts record by ID."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "contacts", "void", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def delete_contacts(self, record_id):
        """Delete a contacts record by ID. Needs a delete-scoped API key."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "contacts", "delete", consumer_id=self._consumer_id, record_id=record_id),
            consumer_id=self._consumer_id)

    def batch_contacts(self, records, item_operation="create"):
        """Run one operation over many contacts records in a single dispatch."""
        return self._client_call("dispatch", self._client._dispatch_body(
            "contacts", "batch", consumer_id=self._consumer_id,
            extra={"records": records, "itemOperation": item_operation}),
            consumer_id=self._consumer_id)

