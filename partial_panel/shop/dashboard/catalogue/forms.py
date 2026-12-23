from django import forms
from oscar.apps.dashboard.catalogue import forms as oscar_forms

from shop.catalogue.models import KIT_PART


class ProductForm(oscar_forms.ProductForm):
    class Meta(oscar_forms.ProductForm.Meta):
        fields = [*oscar_forms.ProductForm.Meta.fields, "coming_soon", "parts"]
        widgets = {
            **oscar_forms.ProductForm.Meta.widgets,
            "parts": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, product_class, *args, **kwargs):
        super().__init__(product_class, *args, **kwargs)
        if product_class.slug == KIT_PART:
            # A part is never sold or listed, so it only needs describing.
            for name in ("is_public", "is_discountable", "coming_soon", "parts"):
                self.fields.pop(name, None)
        elif "parts" in self.fields:
            self.fields["parts"].queryset = self.fields["parts"].queryset.order_by(
                "title"
            )

    def delete_non_child_fields(self):
        # A display count follows its kit, so it has none of these of its own.
        super().delete_non_child_fields()
        for name in ("coming_soon", "parts"):
            self.fields.pop(name, None)

    def primary_form_fields(self):
        # Parts have a section of their own in the editor.
        return [
            field for field in super().primary_form_fields() if field.name != "parts"
        ]
