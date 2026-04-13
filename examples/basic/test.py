from jinja2 import Environment
from jinja2.loaders import DictLoader


def log_render(template_name, rendered):
    """After-render hook that logs rendered output length."""
    print(f"  [hook] rendered {template_name!r}: {len(rendered)} chars")


def strip_html_comments(name, source):
    """Source transform that strips HTML comments from template source."""
    import re

    return re.sub(r"<!--.*?-->", "", source, flags=re.DOTALL)


env = Environment(
    loader=DictLoader(
        {
            "child.html": (
                """\
<!-- Main child template -->
{% extends default_layout or 'default.html' %}
{% import 'helpers.html' as helpers %}
{% macro get_the_answer() %}42{% endmacro %}
{% set title = 'Hello World' %}
{% block body %}
    {{ get_the_answer() }}
    {{ helpers.conspirate() }}
{% endblock %}
""",
                {"content_type": "text/html", "author": "demo"},
            ),
            "default.html": """\
<!doctype html>
<!-- Default layout -->
<title>{{ title }}</title>
{% block body %}{% endblock %}
""",
            "helpers.html": """\
{% macro conspirate() %}23{% endmacro %}
""",
        },
        transforms=[strip_html_comments],
    )
)

# Register an after-render hook for observability
env.render_hooks.append(("after", log_render))

# Retrieve template metadata
meta = env.get_template_metadata("child.html")
print(f"Template metadata: {meta}")

tmpl = env.get_template("child.html")
print(tmpl.render())
