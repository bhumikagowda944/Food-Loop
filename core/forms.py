


from django import forms


class BootstrapFormMixin:
    """Adds Bootstrap 5 classes to every field, and is-invalid to a field with an error."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            css = (
                "form-check-input"
                if isinstance(field.widget, forms.CheckboxInput)
                else "form-control"
            )
            add_class(field.widget, css)

    def full_clean(self):
        super().full_clean()

        for name in self.errors:
            if name in self.fields:
                add_class(self.fields[name].widget, "is-invalid")


def add_class(widget, css):
    classes = widget.attrs.get("class", "").split()

    if css not in classes:
        classes.append(css)

    widget.attrs["class"] = " ".join(classes)
