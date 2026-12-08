"""Pytest options for the integration suite.

Credentials and the instance URL are read from ``CONFLUENCE_USER``,
``CONFLUENCE_TOKEN`` and ``CONFLUENCE_URL``; the ``--user``, ``--token`` and
``--url`` options still take precedence.
"""
import os

import pytest

# pylint: disable=missing-function-docstring

DEFAULT_URL = "https://dirtyagile.atlassian.net/wiki/"
DEFAULT_SPACE = "AD"
CREDENTIAL_OPTIONS = (("--user", "CONFLUENCE_USER"), ("--token", "CONFLUENCE_TOKEN"))


def pytest_addoption(parser):
    parser.addoption("--user", action="store",
            default=os.environ.get("CONFLUENCE_USER"),
            help="Atlassian username/email (default: $CONFLUENCE_USER)")
    parser.addoption("--token", action="store",
            default=os.environ.get("CONFLUENCE_TOKEN"),
            help="Atlassian API token, cloud instances (default: $CONFLUENCE_TOKEN)")
    parser.addoption("--url", action="store",
            default=os.environ.get("CONFLUENCE_URL", DEFAULT_URL),
            help="Atlassian instance URL (default: $CONFLUENCE_URL)")
    parser.addoption("--space", action="store",
            default=os.environ.get("CONFLUENCE_TESTS_SPACE", DEFAULT_SPACE),
            help="Space holding the test container page "
                 "(default: $CONFLUENCE_TESTS_SPACE or AD)")
    parser.addoption("--parent_id", action="store",
            default=os.environ.get("CONFLUENCE_TESTS_PARENT_ID"),
            help="Container page id; when unset, `Pytests` is found or created "
                 "in --space (default: $CONFLUENCE_TESTS_PARENT_ID)")


def pytest_configure(config):
    """Fail fast in CI, where silently skipped integration tests would hide breakage."""
    if not os.environ.get("CI"):
        return
    missing = [env for option, env in CREDENTIAL_OPTIONS if not config.getoption(option)]
    if missing:
        pytest.exit(f"{', '.join(missing)} not set - the tests need a live Confluence instance",
                    returncode=1)


def __required(request, option, env):
    value = request.config.getoption(option)
    if not value:
        pytest.skip(f"{env} (or `{option}`) is not set - skipping, the tests "
                    f"need a live Confluence instance")
    return value


@pytest.fixture(scope="class")
def user(request):
    return __required(request, "--user", "CONFLUENCE_USER")


@pytest.fixture(scope="class")
def token(request):
    return __required(request, "--token", "CONFLUENCE_TOKEN")


@pytest.fixture(scope="class")
def url(request):
    return request.config.getoption("--url")


@pytest.fixture(scope="class")
def space(request):
    return request.config.getoption("--space")


@pytest.fixture(scope="class")
def parent_id(request):
    """Explicit container page id; None means the suite provisions one itself."""
    return request.config.getoption("--parent_id")
