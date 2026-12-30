

from django import forms


class BootstrapFormMixin:
    """
    Automatically adds Bootstrap CSS classes to form fields.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            widget = field.widget

            if isinstance(widget, forms.CheckboxInput):
                css_class = "form-check-input"
            else:
                css_class = "form-control"

            existing_classes = widget.attrs.get("class", "")
            classes = existing_classes.split()

            if css_class not in classes:
                classes.append(css_class)

            if self.is_bound and self.errors:
                if field in self.errors:
                    if "is-invalid" not in classes:
                        classes.append("is-invalid")

            widget.attrs["class"] = " ".join(classes)
