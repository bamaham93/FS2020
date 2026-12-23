from oscar.apps.dashboard.catalogue import forms as oscar_forms


class ProductForm(oscar_forms.ProductForm):
    class Meta(oscar_forms.ProductForm.Meta):
        fields = [*oscar_forms.ProductForm.Meta.fields, "coming_soon"]

    def delete_non_child_fields(self):
        # A display count follows its kit, so it has no setting of its own.
        super().delete_non_child_fields()
        self.fields.pop("coming_soon", None)
