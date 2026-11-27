# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
For releases `< 1.0.0` minor version steps may indicate breaking changes too.

## [0.1.0] - Unreleased

> Requires `ckanext-scheme-sddi >= 0.1.0`

### Added
- HTML for selection of predefined schemas on catalog entry creation
- Auto-select main category group based on dataset type selection
- Hover tooltips with descriptions on main category cards
- `isRawData` and `dataModification` fields with conditional UI visibility for Device category
- Multi-select field for involved organizations
- CSS counter for composite repeating field group numbering
- Category marker colors now use named CSS classes based on main category instead of positional classes
- Distribution wizard (`distribution_wizard.js`): on dataset creation, pre-fills the resource Name field for each `has_*` distribution field answered "Yes", opening one resource form per distribution in sequence
- `after_dataset_update` hook: automatically creates placeholder resources for any `has_*` field set to "Yes" when a dataset is edited and saved (fallback for entries without a resource form step)


### Changed
- Resources are now optional when creating a catalog entry — clicking **Finish** without adding a resource redirects directly to the dataset page
- Registered `IResourceController` so resource update hooks fire correctly for email notifications
- Support for CKAN 2.12, while keeping CKAN 2.11 support; Python 3.9+ (`python_requires`, classifiers 3.9–3.12)
- Templates use Flask endpoint names (`'group.read'`, `'group.index'`, `'group.delete'`, `'dataset.read'`) instead of Pylons-style `controller=`/`action=` arguments, and no longer use the removed `c` object
- Upload buttons use the new `sddi_uploads_enabled(object_type)` helper, which avoids the `h.uploads_enabled must be called with object_type` warning on CKAN 2.12
- The "SDDI resource/new" request checks are logged at debug level instead of as warnings on every POST
- The group page shows the group hierarchy below the description (it read `c.group_dict`, which is no longer set)
- `bleach` is now an install requirement (`setup.cfg`, `requirements.txt`); CKAN 2.12 no longer installs it. The unused `lucparser` requirement was removed
- Templates use `link_for ..., named_route='...'`; a positional route name is ignored by CKAN 2.12
- The homepage featured groups show only the groups inside `main-categories` (the filter never worked before); featured organizations are not filtered
- The init data option is `ckanext.theme_sddi.init_data`, as documented in the README; the old `ckanext.theme-sddi.init_data` is still read
- `ckan.site_intro_paragraph`, `ckan.background_image`, `image_upload`, `clear_image_upload` and `ckanext.theme_sddi.init_data` are declared, so CKAN no longer warns about undeclared options at startup

### Fixed
- CKAN 2.12 did not start: `ModuleNotFoundError: No module named 'bleach'`, and `AttributeError: 'set' object has no attribute 'extend'` (markdown attribute allowlist values are sets in CKAN 2.12)
- The "Request Access" page returned HTTP 500 on CKAN 2.12 (`BuildError` for `restricted.restricted_request_access`) because its breadcrumb links pointed to the current page
- "Trying to include unknown asset: theme_sddi/add_dataset_dropdown_js": the add-dataset dropdown script is inline, so the `{% asset %}` line was removed
- `get_names_in_main_category()` always returned `None` (results stored under `name`, read from `names`; the query also selected the parents of `main-categories` instead of its children)
- Homepage featured groups/organizations failed on SQLAlchemy 2.0 (CKAN 2.11+): raw SQL is now wrapped in `text()` and uses a bind parameter
- The "Request Access" page failed with a template syntax error (missing quote in the breadcrumb link)
- Group tree links used the non-existent `group_read` endpoint
- The "access granted" email was never sent: `_()` was undefined and the resource link used Pylons-style arguments
- `resource_search` failed with a `TypeError`; `resource_view_list` failed with `AttributeError` for unknown resources
- User registration could fail with `AttributeError` (`logic.NotFound` does not exist in this extension) when a group lookup failed
- Indexing a dataset failed with `IndexError` when one of its groups has no parent group
- Removed the `cgi` import (deprecated, removed in Python 3.13)
- The JavaScript bundle was not minified: `webassets.yaml` used `filter:` instead of `filters:`. The `spatial_form_js` bundle now also has an `output:` file, which webassets needs once the filter runs (without it, every new/edit dataset form returned HTTP 500 with "BuildError: No output target found")
- Removed template-boilerplate tests that failed on every CKAN version; added tests for the plugin, helpers and restricted access logic
- Removed deprecated `h.popular` helper call from resource template that caused a crash when a restricted resource was rendered
- Composite repeating display crash when `form_blanks` is not defined
- Composite repeating display: each subfield now shown on its own line
- MultiPoint geometry constraint enforced for sensor group devices
- CRS fields shown only when a spatial data type is selected in Dataset and Documents form
- Leaflet.draw toolbar icons now visible in the spatial extent form
- Multiple topics can now be assigned to a catalog entry (see [#21](https://github.com/MarijaKnezevic/ckanext-theme-sddi/issues/21))
- Images in markdown descriptions can now be resized using `width`, `height`, and `style` attributes (see [#20](https://github.com/MarijaKnezevic/ckanext-theme-sddi/issues/20))

## [0.0.4] - 2025-02-18

### Fixed
 - Middleware fix (see [#15](https://github.com/MarijaKnezevic/ckanext-theme-sddi/pull/15) )
 - Update logic for the missing resources (see [#18](https://github.com/MarijaKnezevic/ckanext-theme-sddi/pull/18) )
 - Typo fixing
 - Show map when displaying spatial metadata field

## [0.0.3] - 2025-02-04
### Fixed
Facets to correctly show topics

## [0.0.2] - 2025-01-23

### Added
Translations for filters on dataset page

### Fixed
Path to the location of the images in the main category and theme, and the images on the mail page
  
## [0.0.1] - 2024-10-04
- Initial release
- Compatibility with CKAN 2.11.

## [template] - YYYY-MM-DD

### Added

### Changed

### Removed

### Fixed

### Security

### Deprecated

### Known issues

[Unreleased]: https://github.com/MarijaKnezevic/ckanext-theme-sddi/compare/0.1.0...HEAD
[0.1.0]: https://github.com/MarijaKnezevic/ckanext-theme-sddi/compare/0.0.4...0.1.0
[0.0.4]: https://github.com/MarijaKnezevic/ckanext-theme-sddi/compare/0.0.3...0.0.4
[0.0.3]: https://github.com/MarijaKnezevic/ckanext-theme-sddi/compare/0.0.2...0.0.3
[0.0.2]: https://github.com/MarijaKnezevic/ckanext-theme-sddi/compare/0.0.1...0.0.2
[0.0.1]: https://github.com/MarijaKnezevic/ckanext-theme-sddi/releases/tag/0.0.1
[template]: https://keepachangelog.com/en/1.0.0/
