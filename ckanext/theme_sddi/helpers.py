import os
import json
import copy
import requests
import sqlalchemy as sa

import ckan.model as model
from ckan.plugins import toolkit as tk
from ckan.lib.dictization import model_dictize
from ckanext.hierarchy import helpers
from ckan.lib.helpers import MARKDOWN_TAGS, MARKDOWN_ATTRIBUTES, html_auto_link
from markdown import markdown
from bleach import clean as bleach_clean
from markupsafe import Markup


HERE = os.path.dirname(__file__)
# def groups():
#     query = model.Group.all(group_type='group')

#     def convert_to_dict(user):
#         out = {}
#         for k in ['id', 'name', 'title']:
#             out[k] = getattr(user, k)
#         return out

#     out = map(convert_to_dict, query.all())
#     return out


def group_tree_g(organizations=[], type_="groups"):
    full_tree_list = tk.get_action("group_tree_g")({}, {"type": type_})

    if not organizations:
        return full_tree_list
    else:
        filtered_tree_list = helpers.group_tree_filter(organizations, full_tree_list)
        return filtered_tree_list


def group_tree_section_g(id_, type_="groups", include_parents=True):
    return tk.get_action("group_tree_section")(
        {}, {"id": id_, "type": type_, "include_parents": include_parents}
    )


def group_tree_crumbs(id_):
    """Returns list of dicts with
      + either shortname (if available) or title (alternatively) and
      + id and
      + url
    for <id_> and all parents.

    """
    tree_node = tk.get_action("group_show")({}, {"id": id_})
    crumbs = [
        {
            "crumbname": tree_node.get("shortname") or tree_node.get("title"),
            "id": id_,
            "url": tk.url_for("group.read", id=id_),
        }
    ]
    if tree_node["groups"]:
        id_parent = tree_node["groups"][0]["name"]
        return group_tree_crumbs(id_parent) + crumbs
    else:
        return crumbs


def get_allowable_children_groups(group_id):
    if group_id:
        group = model.Group.get(group_id)
        if group == None:
            return []
        allowable_parent_groups = group.get_children_group_hierarchy(type="group")
    else:
        allowable_parent_groups = model.Group.all(group_type="group")
    return allowable_parent_groups


def get_selected_group(groups, parent_group):
    """Return a list of groups selected for a datase."""

    group_list = get_allowable_children_groups(parent_group)

    group_name = []
    for gr in group_list:
        group_name.append(gr[1])

    category_gr = []
    for name in group_name:
        for selected_gr in groups:
            if selected_gr["name"] == name:
                # category_gr.append(selected_gr['title'])
                category_gr.append(selected_gr)

    return category_gr


def group_tree_get_longname_g(id_, default="", type_="groups"):
    tree_node = tk.get_action("group_show")({}, {"id": id_})
    longname = tree_node.get("longname", default)
    if not longname:
        return default
    return longname


def get_group_image(group_id):
    if group_id:
        group = model.Group.get(group_id)
        return group.image_url
    return


def get_recently_modified_group(_type):
    num = int(tk.config.get("ckanext.grouphierachy.homepage.group_show", 4))

    data_dict = {"type": _type, "sort": "package_count"}
    if _type == "group":
        # Featured groups: only the main categories (organizations are not
        # members of "main-categories", so they are not filtered)
        allowed_groups = get_names_in_main_category()
        if allowed_groups:
            data_dict["groups"] = allowed_groups
    action = f"{_type}_list"
    groups = tk.get_action(action)({}, data_dict)

    sorted_groups = []
    _groups = []
    if groups:
        for group in groups:
            groupobj = model.Session.query(model.Group).filter_by(name=group).first()
            context = {"model": model, "session": model.Session}
            group_dict = model_dictize.group_dictize(groupobj, context)
            _groups.append(group_dict)
        sorted_groups = sorted(
            _groups,
            key=lambda grp: [pkg.get('metadata_modified') for pkg in grp.get('packages') if pkg],
            reverse=True,
        )
    return sorted_groups[:num]


def get_init_data():
    # ckanext.theme_sddi.init_data = example.json
    # make sure the .json file is inside theme-sddi directory,
    # otherwise it won't work
    # if the .json file is not set in the .ini it would fall to the default one
    # (the old key ckanext.theme-sddi.init_data is still read for existing
    # configurations)
    filepath = (
        tk.config.get("ckanext.theme_sddi.init_data")
        or tk.config.get("ckanext.theme-sddi.init_data")
        or "init_data.json"
    )

    if tk.h.is_url(filepath):
        url = filepath
        response = requests.get(url)

        if response.status_code == 200:
            if is_github_url(url):
                content = response.json()['payload']['blob']['rawBlob']
                data = json.loads(content)
            else:
                data = response.json()

    else:
        with open(os.path.join(HERE, filepath), encoding="utf-8") as f:
            data = json.load(f)

    return data


def get_names_in_main_category():
    """Names of the active groups inside the "main-categories" group.

    Returns None if there is no such group or it has no children.
    """
    # SQLAlchemy 2.0 (CKAN 2.11+) needs text() for raw SQL.
    # A child group is stored as member(group_id=<parent>, table_id=<child>).
    query = model.Session.execute(
        sa.text(
            'SELECT child.name FROM "group" child '
            'JOIN member m ON m.table_id = child.id '
            'JOIN "group" parent ON parent.id = m.group_id '
            "WHERE parent.name = 'main-categories' "
            "AND m.table_name = 'group' AND m.state = 'active' "
            "AND child.state = 'active'"
        )
    )
    names = [row[0] for row in query.fetchall()]
    return names or None


def is_github_url(url):
    from urllib.parse import urlparse
    parsed_url = urlparse(url)
    return parsed_url.netloc.endswith('github.com')


_SDDI_MARKDOWN_ATTRIBUTES = copy.deepcopy(MARKDOWN_ATTRIBUTES)
# Values are lists up to CKAN 2.11 and sets in CKAN 2.12
_SDDI_MARKDOWN_ATTRIBUTES['img'] = list(
    _SDDI_MARKDOWN_ATTRIBUTES.get('img', [])) + ['width', 'height', 'style']


def render_markdown(data, auto_link=True, allow_html=False):
    """Like CKAN's render_markdown but allows width/height/style on img tags.

    Skips RE_MD_HTML_TAGS pre-stripping so that <img> tags survive into bleach,
    which then sanitizes them against the extended allowlist.
    """
    if not data:
        return ''
    if allow_html:
        data = markdown(data.strip())
    else:
        data = bleach_clean(
            markdown(data.strip()), strip=True,
            tags=MARKDOWN_TAGS,
            attributes=_SDDI_MARKDOWN_ATTRIBUTES)
    if auto_link:
        data = html_auto_link(data)
    return Markup(data)


def is_spatial_enabled():
    if 'spatial_query' in tk.config.get("ckan.plugins"):
        return True
    return False


def restricted_get_user_id():
    if tk.current_user.is_anonymous:
        return ''
    return tk.current_user.name


def sddi_uploads_enabled(object_type):
    """h.uploads_enabled for CKAN 2.11 and 2.12.

    CKAN 2.12 expects the upload type (admin, group, user, resource) and logs
    a deprecation warning without it; CKAN 2.11 does not accept it. If no
    CKAN 2.12 file storage is configured for the type, CKAN still uploads to
    ckan.storage_path, so the legacy check (storage path or an IUploader
    plugin) also enables uploads.
    """
    try:
        enabled = tk.h.uploads_enabled(object_type)
    except TypeError:  # CKAN 2.11
        enabled = False
    if enabled:
        return True
    if tk.config.get("ckan.storage_path"):
        return True
    import ckan.plugins as plugins
    return any(True for _ in plugins.PluginImplementations(plugins.IUploader))


def sddi_get_organizations(field=None):
    try:
        orgs = tk.get_action('organization_list')(
            {'ignore_auth': True},
            {'all_fields': True}
        )
        return [
            {'value': org['name'], 'label': org.get('display_name') or org.get('title') or org['name']}
            for org in orgs
        ]
    except Exception:
        return []
