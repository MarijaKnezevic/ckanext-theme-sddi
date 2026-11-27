"""Tests for helpers.py and the restricted access logic."""
import pytest

import ckan.tests.factories as factories

import ckanext.theme_sddi.helpers as helpers
from ckanext.theme_sddi.logic import restricted_check_user_resource_access


@pytest.mark.ckan_config("ckan.plugins", "theme_sddi")
@pytest.mark.usefixtures("with_plugins", "clean_db")
def test_get_names_in_main_category():
    # Raw SQL strings fail on SQLAlchemy 2.0 (CKAN 2.11+) without text();
    # the function also used to return None because of a wrong key/join.
    assert helpers.get_names_in_main_category() is None

    parent = factories.Group(name="main-categories")
    child = factories.Group(groups=[{"name": parent["name"]}])
    factories.Group()  # not a main category

    assert helpers.get_names_in_main_category() == [child["name"]]


def test_markdown_allows_img_size():
    html = helpers.render_markdown('<img src="x.png" width="10">',
                                   allow_html=False)
    assert 'width="10"' in html


@pytest.mark.ckan_config("ckan.plugins", "theme_sddi")
@pytest.mark.usefixtures("with_plugins", "clean_db", "with_request_context")
def test_group_tree_crumbs_links_to_group_page():
    group = factories.Group()
    crumbs = helpers.group_tree_crumbs(group["name"])
    assert crumbs[-1]["url"].endswith("/group/" + group["name"])


@pytest.mark.ckan_config("ckan.storage_path", "/tmp/ckan-storage")
@pytest.mark.usefixtures("with_request_context")
def test_sddi_uploads_enabled_with_storage_path():
    assert helpers.sddi_uploads_enabled("group") is True


@pytest.mark.parametrize("level,user,expected", [
    ("public", None, True),
    ("registered", None, False),
    ("registered", "someone", True),
    ("only_allowed_users", "someone", False),
    ("only_allowed_users", "allowed", True),
])
def test_restricted_access(level, user, expected):
    resource = {"restricted_level": level, "allowed_users": "allowed"}
    result = restricted_check_user_resource_access(user, resource, {})
    assert result["success"] is expected
