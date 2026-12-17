import json

from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe

try:
    from pygments import highlight
    from pygments.formatters import HtmlFormatter
    from pygments.lexers import JsonLexer

    HAS_PYGMENTS = True
except ImportError:
    HAS_PYGMENTS = False

from apps.core.adminmixins import AutoModelAdminMixin
from apps.log.models import ActionLog, AdminLog
from apps.utils.mixins.admin.core import NoAddAdminMixin


def _render_pretty_json(value):
    """Format JSON payload for Django admin readonly display, using Pygments when installed."""
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except (TypeError, json.JSONDecodeError):
            pass

    formatted = json.dumps(value, sort_keys=True, indent=2, default=str)
    if not HAS_PYGMENTS:
        return format_html("<pre>{}</pre>", formatted)

    formatter = HtmlFormatter(style="colorful")
    highlighted = highlight(formatted, JsonLexer(), formatter)
    style = f"<style>{formatter.get_style_defs()}</style><br>"
    return mark_safe(style + highlighted)


@admin.register(AdminLog)
class AdminLog(AutoModelAdminMixin, NoAddAdminMixin, admin.ModelAdmin):
    pass


@admin.register(ActionLog)
class ActionLogAdmin(AutoModelAdminMixin, NoAddAdminMixin, admin.ModelAdmin):
    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))
        return readonly_fields + [
            "get_object_instance",
        ]

    def get_object_instance(self, obj):
        return _render_pretty_json(obj.object_instance)
