"""Tests for plugin.py (CKAN 2.11 and 2.12)."""
import pytest

import ckan.plugins as plugins
import ckan.plugins.toolkit as tk
import ckan.tests.factories as factories
import ckan.tests.helpers as helpers


@pytest.mark.ckan_config("ckan.plugins", "theme_sddi")
@pytest.mark.usefixtures("with_plugins")
def test_plugin_loaded():
    assert plugins.plugin_loaded("theme_sddi")


@pytest.mark.ckan_config("ckan.plugins", "theme_sddi")
@pytest.mark.usefixtures("with_plugins", "with_request_context")
def test_helpers_registered():
    assert tk.h.sddi_uploads_enabled("group") in (True, False)
    assert tk.h.restricted_get_user_id() == ""


@pytest.mark.ckan_config("ckan.plugins", "theme_sddi")
@pytest.mark.usefixtures("with_plugins", "clean_db", "clean_index")
def test_dataset_in_group_without_parent_is_indexed():
    # before_dataset_index used to fail with IndexError for such groups
    group = factories.Group()
    dataset = factories.Dataset(groups=[{"name": group["name"]}])

    result = helpers.call_action("package_search", q="id:" + dataset["id"])
    assert result["count"] == 1


@pytest.mark.ckan_config("ckan.plugins", "theme_sddi")
@pytest.mark.usefixtures("with_plugins", "clean_db", "with_request_context")
def test_resource_view_list_unknown_resource():
    with pytest.raises(tk.ObjectNotFound):
        helpers.call_action("resource_view_list", id="does-not-exist")


@pytest.mark.ckan_config("ckan.plugins", "theme_sddi")
@pytest.mark.usefixtures("with_plugins", "clean_db", "clean_index",
                         "with_request_context")
def test_resource_search():
    # used to fail with TypeError (wrong number of arguments)
    factories.Resource(name="sddi-resource")
    result = helpers.call_action("resource_search", query="name:sddi-resource")
    assert result["count"] == 1
