"""Synthetic tests verifying that DictLoader properly reflects mapping
changes when templates are reloaded.
"""

from jinja2 import Environment
from jinja2.loaders import DictLoader


class TestDictLoaderCacheInvalidation:
    """When the underlying mapping of a DictLoader is mutated, templates
    retrieved through the environment must reflect the new source."""

    def test_updated_mapping_value_is_rendered(self):
        """Changing a mapping value and re-fetching the template should
        produce the new output."""
        mapping = {"page": "original"}
        env = Environment(loader=DictLoader(mapping))
        assert env.get_template("page").render() == "original"

        mapping["page"] = "updated"
        assert env.get_template("page").render() == "updated"

    def test_multiple_updates_are_reflected(self):
        """Successive mutations must each be picked up."""
        mapping = {"t": "first"}
        env = Environment(loader=DictLoader(mapping))
        assert env.get_template("t").render() == "first"

        mapping["t"] = "second"
        assert env.get_template("t").render() == "second"

        mapping["t"] = "third"
        assert env.get_template("t").render() == "third"

    def test_dynamic_template_with_variable(self):
        """A template using a variable should re-render with new source
        after the mapping is updated."""
        mapping = {"greet": "Hello {{ name }}"}
        env = Environment(loader=DictLoader(mapping))
        assert env.get_template("greet").render(name="Alice") == "Hello Alice"

        mapping["greet"] = "Hi {{ name }}!"
        assert env.get_template("greet").render(name="Bob") == "Hi Bob!"

    def test_uptodate_returns_false_after_mutation(self):
        """The uptodate callable returned by get_source must detect
        when the mapping entry has changed."""
        mapping = {"x": "a"}
        loader = DictLoader(mapping)
        env = Environment(loader=loader)

        _, _, uptodate = loader.get_source(env, "x")
        assert uptodate() is True

        mapping["x"] = "b"
        assert uptodate() is False

    def test_cache_invalidation_without_transforms(self):
        """Even when no transforms are configured, mapping mutations
        must still be visible after re-fetching."""
        mapping = {"demo": "{{ val }}"}
        env = Environment(loader=DictLoader(mapping))
        assert env.get_template("demo").render(val=1) == "1"

        mapping["demo"] = "{{ val * 2 }}"
        assert env.get_template("demo").render(val=5) == "10"
