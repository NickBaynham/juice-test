"""Test data model for an arbitrary login credential pair.

Unlike framework.models.user.User (which is shaped for SauceDemo's
``username/password/role`` triple), this model holds an email + password pair
and an ``expected_to_authenticate`` flag so negative-path tests can assert
their own intent.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LoginCredential:
    email: str
    password: str
    expected_to_authenticate: bool = False
