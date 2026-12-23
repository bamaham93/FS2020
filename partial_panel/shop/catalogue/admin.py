from oscar.apps.catalogue.admin import *
from oscar.apps.catalogue.admin import ProductAdmin

ProductAdmin.list_display = (*ProductAdmin.list_display, "coming_soon")
ProductAdmin.list_filter = (*ProductAdmin.list_filter, "coming_soon")
